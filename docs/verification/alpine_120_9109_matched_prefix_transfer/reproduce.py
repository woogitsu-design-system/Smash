#!/usr/bin/env python3
"""Verify archived 120/9109 measurements or reproduce the frozen pair on Linux."""

import argparse
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import shutil
import struct
import subprocess
import tempfile

ARCHIVE = Path(__file__).resolve().parent
REVISION = '9234ddc919f3f8c0320a18cb496abcb2401d75b9'
TREE = 'c45535a9da14f6f3f4b45457bcf51a5bd40293b0'
ANCHOR = 'c9b6a33ae7e914bc146d5567c4a278d21b0441a1'
FREEZE = 'd18620298e1bf637a9b5df271433ed21a063f2d5262c38bb348ae1b39978346c'
LAUNCHER = '21912a9f6e3ab7a4b972c6282d8d4ea3023484b6bca1ec9b8e313b20f78a5fa2'
ARMS = ('stock', 'prefix')
ENGINE_NAME = 'Godot_v4.6-stable_linux.x86_64'
REPO_PREFIX = '/workspace/work/Snack-smash/'
HISTORY = 'docs/verification/alpine_heldout_f6_shadow/120'
MEASURED = {
    'run/terminal.json': '425177c77e3a18d839c313ce6588c05326c07a1d7c636cf5449f39f22a42ce42',
    'audit.stdout.json': '80ed724b0fcc80e82f293c4504cb243ce33d514a8df5eba310b62de5d4b7634f',
}
ERRORS = (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, OverflowError,
          StopIteration, struct.error, subprocess.SubprocessError, KeyboardInterrupt)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return sha256(raw).hexdigest()


def pinned(path, expected):
    need(path.is_file() and not path.is_symlink(), f'Pinned regular file is missing: {path}')
    raw = path.read_bytes()
    need(digest(raw) == expected, f'Hash differs: {path}')
    return raw


def pairs(raw):
    for line in raw.decode().splitlines():
        yield line.split(maxsplit=1)


def git(repo, *args):
    return ['git', '--no-optional-locks', '-C', str(repo), *args]


def git_text(repo, *args):
    return subprocess.check_output(git(repo, *args), text=True)


def blob(repo, path):
    return subprocess.check_output(git(repo, 'show', f'{REVISION}:{path}'))


def verify_pins(repo, engine):
    inputs = ARCHIVE / 'inputs'
    source = ARCHIVE / 'launch'
    manifest = pinned(inputs / 'freeze.sha256', FREEZE)
    for expected, name in pairs(manifest):
        pinned(inputs / name, expected)
    launcher = pinned(source / 'launcher.sha256', LAUNCHER)
    for expected, old_path in pairs(launcher):
        name = Path(old_path).name
        pinned((inputs if name == 'freeze.sha256' else source) / name, expected)

    actions = json.loads((inputs / 'commands.json').read_bytes())
    plan = json.loads((inputs / 'plan.json').read_bytes())
    equivalence = plan['source_equivalence']
    need(git_text(repo, 'rev-parse', f'{REVISION}^{{tree}}').strip() == TREE, 'Recorded Git tree differs')
    subprocess.run(git(repo, 'merge-base', '--is-ancestor', ANCHOR, REVISION), check=True)
    actual = sorted(git_text(repo, 'diff', '--name-only', ANCHOR, REVISION, '--', '.', ':!docs').splitlines())
    need(actual == ['tests/gameplay/test_turntable.gd'] and set(actual) <= set(equivalence['allowed_non_docs_changes'])
         and not git_text(repo, 'diff', '--name-only', ANCHOR, REVISION, '--', *equivalence['identical_paths']),
         'Recorded source does not preserve the frozen runtime')
    for expected, name in pairs((inputs / 'source.sha256').read_bytes()):
        need(digest(blob(repo, name)) == expected, f'Pinned runtime blob differs: {name}')
    for expected, old_path in pairs((inputs / 'evidence.sha256').read_bytes()):
        if old_path.startswith(REPO_PREFIX):
            name = old_path.removeprefix(REPO_PREFIX)
            need(digest(blob(repo, name)) == expected, f'Pinned historical blob differs: {name}')
        else:
            need(Path(old_path).name == ENGINE_NAME and expected == plan['engine']['sha256'],
                 'Historical engine pin differs')
    if engine is not None:
        need(os.access(engine, os.X_OK), 'Pinned Linux Godot executable is not accessible')
        pinned(engine, plan['engine']['sha256'])

    fixture = pinned(inputs / 'level_9109.json', plan['fixture']['sha256'])
    need(fixture == blob(repo, f'{HISTORY}/calibrated.json'), 'Historical calibrated fixture differs')
    audit = runpy.run_path(str(source / 'check_run.py'))
    audit['check_fixture_controls'](audit['decode'](fixture), audit['decode'](blob(repo, f'{HISTORY}/raw.json')),
                                    plan['controls']['target_ids'])
    return actions, plan, fixture, audit


def search_readback(arm, directory, exit_code, audit):
    log = directory / 'search.log'
    proof = directory / 'solution_9109.json'
    if arm == 'stock':
        result = audit['stock_search_packet'](proof, log, exit_code)
        result.pop('proof')
        return result

    report = directory / 'report.json'
    packet = audit['read'](report)
    result = audit['search_packet'](packet)
    status = result['status']
    markers = [line for line in audit['native_lines'](log) if line.startswith('PREFIX_SEARCH ')]
    need(exit_code == audit['SEARCH_STATUS'][status] and markers == [f'PREFIX_SEARCH {status}'],
         'Prefix disposition, exit or terminal marker differs')
    return result | {key: packet[key] for key in ('depth_rows', 'search_simulations', 'candidate_simulations',
                                                 'root_replays', 'exact_replays')} | {
        'report_sha256': digest(report.read_bytes()), 'log_sha256': digest(log.read_bytes())}


def replay_readback(arm, log, proof, search, audit):
    aims = audit['read'](proof)['shots']
    need(audit['aim_bits'](aims) == search['aim_f32_be_hex'], f'{arm} replay input does not match searched aims')
    exact = audit['replay_packet'](log, aims)
    status = 'qualified' if exact['outcome'] == 'qualified_win' else 'nonqualifying'
    counts = exact['record']['removed']
    result = {'status': status, 'search': search,
              'fresh_replay': exact | {'proof_sha256': digest(proof.read_bytes()), 'log_sha256': digest(log.read_bytes())},
              'independent_prefixes_completed': len(counts),
              'independent_prefixes_attempted': len(counts) + int('unfired_prefix' in exact['record'])}
    if arm == 'prefix':
        result['provisional_vs_fresh'] = audit['differences'](search['counts'], counts)
    return result


def verify_measurement(actions, audit):
    for name, expected in MEASURED.items():
        pinned(ARCHIVE / name, expected)
    run = ARCHIVE / 'run'
    read = audit['read']
    recorded = read(run / 'terminal.json')
    published = read(ARCHIVE / 'audit.stdout.json')
    pre = read(run / 'preflight.json')
    inventory = audit['verify_inventory'](run, recorded)
    need(pre == recorded['preflight'] and pre['revision'] == REVISION and pre['command_templates'] == actions
         and pre['arm_order'] == list(ARMS) and recorded['status'] == published['status'] == 'complete'
         and recorded['exit'] == 0 and recorded['fixed_denominator'] == published['pair_denominator'] == 1
         and published['artifact_count'] == len(inventory)
         and published['terminal_sha256'] == MEASURED['run/terminal.json'], 'Sealed pair provenance differs')
    pinned(run / 'fixture.input.json', pre['fixture_sha256'])

    arms = {}
    for arm in ARMS:
        search_dir = run / arm / 'search'
        proof = search_dir / 'solution_9109.json'
        receipt = read(search_dir / 'search.native.json')
        need(receipt == recorded['arms'][arm]['native']['search'], f'{arm} search receipt differs')
        result = search_readback(arm, search_dir, receipt['exit'], audit)
        state = result['status']
        if state == 'exhausted':
            need(not (run / arm / 'replay').exists(), f'Exhausted {arm} search has replay')
            if arm == 'prefix':
                need(not proof.exists(), 'Exhausted prefix search has winning proof')
            observed = {'status': state, 'search': result, 'fresh_replay': None,
                        'independent_prefixes_completed': 0, 'independent_prefixes_attempted': 0}
        else:
            need(state in {'stock_win', 'provisional_win'}, f'Sealed {arm} search is incomplete')
            if arm == 'prefix':
                report = search_dir / 'report.json'
                audit['transfer_proof'](proof, read(report), report)
                result['proof_sha256'] = digest(proof.read_bytes())
            replay = run / arm / 'replay'
            receipt = read(replay / 'replay.native.json')
            need(receipt == recorded['arms'][arm]['native']['replay'] and receipt['exit'] == 0
                 and receipt['proof_sha256_before'] == receipt['proof_sha256_after'] == result['proof_sha256'],
                 f'{arm} replay receipt differs')
            observed = replay_readback(arm, replay / 'replay.log', proof, result, audit)
        expected = published['arms'][arm]
        need(all(expected[key] == value for key, value in observed.items()), f'{arm} published audit differs')
        arms[arm] = observed
    compared = audit['compare_arms'](*(arms[arm] for arm in ARMS))
    need(all(published[key] == value for key, value in compared.items())
         and recorded['pair_outcome'] == compared['pair_outcome'], 'Published paired classification differs')
    return arms, compared


def quiet_window():
    rows = subprocess.check_output(['ps', '-eo', 'stat=,comm='], text=True).splitlines()
    need(not any(state[0] not in 'ZX' and name.casefold().startswith('godot')
                 for state, name in (line.split(maxsplit=1) for line in rows if line.strip())),
         'Another Godot process is running')


def native(directory, phase, argv, ambient, options, timeout, keys):
    directory.mkdir()
    log = directory / f'{phase}.log'
    receipt = {'argv': argv, 'environment': options, 'exit': None, 'timeout_s': timeout}
    try:
        quiet_window()
        with tempfile.TemporaryDirectory(prefix=f'.{phase}-userdata-', dir=directory) as home:
            xdg = {key: str(Path(home) / key.split('_')[1].lower()) for key in keys}
            for path in xdg.values():
                Path(path).mkdir()
            with log.open('x') as stream:
                try:
                    result = subprocess.run(argv, env=ambient | xdg | options, stdout=stream, stderr=subprocess.STDOUT,
                                            timeout=timeout)
                    receipt['exit'] = result.returncode
                except subprocess.TimeoutExpired:
                    receipt['exit'] = 'timeout'
        quiet_window()
        return receipt['exit']
    finally:
        receipt['log_sha256'] = digest(log.read_bytes()) if log.exists() else None
        write(directory / f'{phase}.native.json', receipt)


def write(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2) + '\n')


def unpack_project(repo, project):
    project.mkdir()
    with subprocess.Popen(git(repo, 'archive', REVISION), stdout=subprocess.PIPE) as archive:
        tar = subprocess.run(['tar', '-xf', '-', '-C', str(project)], stdin=archive.stdout)
        archive.stdout.close()
        need(archive.wait() == 0 and tar.returncode == 0, 'Could not materialize the pinned Git project')


def vacant(path):
    return not path.exists() and not path.is_symlink()


@contextmanager
def install(files, *, include_uids=False):
    sidecars = [path.with_suffix('.gd.uid') for path in files] if include_uids else []
    need(all(map(vacant, (*files, *sidecars))), 'A private installation path is already occupied')
    installed = []
    try:
        for path, raw in files.items():
            with path.open('xb') as stream:
                installed.append(path)
                stream.write(raw)
        yield
    finally:
        for path in (*installed, *sidecars):
            path.unlink(missing_ok=True)
        need(all(map(vacant, (*files, *sidecars))), 'Temporary native inputs were not removed')


def run_arm(arm, folder, project, engine, fixture, actions, audit, ambient):
    folder.mkdir()
    search_dir = folder / 'search'
    report = search_dir / 'report.json'
    proof = search_dir / 'solution_9109.json'
    installed, shadow = (project / actions[key] for key in ('sandbox_level_path', 'forbidden_shadow'))
    overlays = {project / name: (ARCHIVE / 'launch' / Path(name).name).read_bytes() for name in actions['overlay_paths']}

    def invoke(phase, directory):
        searching = phase != 'replay'
        substitutions = {'<pinned-godot>': str(engine), '<private-project>': str(project),
                         '<absolute-fresh-search-report>': str(report), '<absolute-search-directory>': str(search_dir),
                         '<exact-proof>': str(proof)}
        config = actions[phase]
        argv = [substitutions.get(argument, argument) for argument in config['argv']]
        need(not any(argument.startswith('<') for argument in argv), f'Unresolved {phase} argument')
        expected = {installed: fixture}
        if phase == 'prefix_search':
            expected.update(overlays)
        else:
            need(all(vacant(path) and vacant(path.with_suffix('.gd.uid')) for path in overlays),
                 'An overlay is present outside experimental search')
        if not searching:
            expected[proof] = proof.read_bytes()
        for moment in ('before', 'after'):
            need(vacant(shadow) and all(path.read_bytes() == raw for path, raw in expected.items()),
                 f'Native inputs differ {moment} {phase}')
            if moment == 'before':
                exit_code = native(directory, 'search' if searching else 'replay', argv, ambient,
                                   config['environment'], config['timeout_s'], actions['xdg_keys'])
        return exit_code

    need(vacant(shadow), 'Campaign shadows the frozen private fixture')
    with install({installed: fixture}):
        with install(overlays if arm == 'prefix' else {}, include_uids=True):
            search_exit = invoke(f'{arm}_search', search_dir)
        search = search_readback(arm, search_dir, search_exit, audit)
        state = search['status']
        if state == 'exhausted':
            if arm == 'prefix':
                need(vacant(proof), 'Exhausted prefix search unexpectedly wrote a replay proof')
            return {'status': state, 'search': search, 'fresh_replay': None,
                    'independent_prefixes_completed': 0, 'independent_prefixes_attempted': 0}
        need(state in {'stock_win', 'provisional_win'}, f'{arm} search is incomplete')
        if arm == 'prefix':
            packet = audit['read'](report)
            write(proof, {'schema': 1, 'seed': audit['SEED'], 'level': audit['LEVEL'],
                          'fixture_sha256': digest(fixture), 'required': audit['REQUIRED'],
                          'three_star_max_shots': audit['CAP'], 'source_report_sha256': search['report_sha256'],
                          'shots': packet['shots']})
            audit['transfer_proof'](proof, packet, report)
            search['proof_sha256'] = digest(proof.read_bytes())
        pinned(proof, search['proof_sha256'])
        replay_dir = folder / 'replay'
        need(invoke('replay', replay_dir) == 0, f'{arm} proof did not complete stock replay')
        return replay_readback(arm, replay_dir / 'replay.log', proof, search, audit)


def reproduce(repo, out, engine, actions, plan, fixture, audit, reference, measured_pair):
    project_root = Path(git_text(repo, 'rev-parse', '--show-toplevel').strip()).resolve()
    need(not out.is_relative_to(project_root) and not out.is_relative_to(ARCHIVE),
         'Choose a new output directory outside the checkout and archive')
    out.mkdir()
    terminal = {'status': 'incomplete', 'exit': 2, 'revision': REVISION, 'fixture_sha256': digest(fixture), 'arms': {}}
    ambient = {key: value for key, value in os.environ.items()
               if key not in actions['clear_env_names'] and not key.startswith(tuple(actions['clear_env_prefixes']))}
    try:
        with tempfile.TemporaryDirectory(prefix='.project-', dir=out) as home:
            project = Path(home) / 'source'
            unpack_project(repo, project)
            version = native(out / 'version', 'version', [str(engine), '--version'], ambient, {}, 30,
                             actions['xdg_keys'])
            need(version == 0 and (out / 'version/version.log').read_text().strip() == plan['engine']['version'],
                 'Pinned engine banner differs')
            result = native(out / 'import', 'import', [str(engine), '--headless', '--path', str(project), '--import'],
                            ambient, {}, 600, actions['xdg_keys'])
            log = out / 'import/import.log'
            audit['native_lines'](log)
            need(result == 0 and (project / '.godot/imported').is_dir(), 'Private project import failed')
            for arm in ARMS:
                try:
                    terminal['arms'][arm] = run_arm(arm, out / arm, project, engine, fixture, actions, audit, ambient)
                except ERRORS as error:
                    terminal['arms'][arm] = {'status': 'incomplete', 'error': str(error) or 'Interrupted'}
                    if isinstance(error, KeyboardInterrupt):
                        raise
                    quiet_window()
                    names = (*actions['overlay_paths'], actions['sandbox_level_path'], actions['forbidden_shadow'])
                    need(all(vacant(project / name) for name in names),
                         'Private arm inputs did not restore')
                    need(all(vacant((project / name).with_suffix('.gd.uid')) for name in actions['overlay_paths']),
                         'A private overlay UID remains')
            compared = audit['compare_arms'](*(terminal['arms'][arm] for arm in ARMS))
            terminal.update(compared)
            terminal['archive_comparison'] = compare_archive(terminal['arms'], reference, compared, measured_pair)
            if compared['pair_outcome'] != 'incomplete':
                terminal.update(status='complete', exit=0)
    except ERRORS as error:
        terminal.update(status='incomplete', exit=2, error=str(error) or 'Interrupted')
    write(out / 'terminal.json', terminal)
    print(json.dumps(terminal, sort_keys=True))
    return terminal['exit']


def compare_archive(arms, reference, observed, measured):
    comparisons = {'pair_outcome_matches': observed['pair_outcome'] == measured['pair_outcome']}
    for arm in ARMS:
        fresh, archived = arms[arm], reference[arm]
        entry = {'classification_matches': fresh['status'] == archived['status']}
        if all(row.get('fresh_replay') for row in (fresh, archived)):
            entry['counts_match'] = (fresh['fresh_replay']['record']['removed'] ==
                                     archived['fresh_replay']['record']['removed'])
            entry['exact_aims_match'] = fresh['search']['aim_f32_be_hex'] == archived['search']['aim_f32_be_hex']
        comparisons[arm] = entry
    return comparisons


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, type=Path, help='Git checkout containing the recorded commit')
    parser.add_argument('--out', type=Path, help='A new output directory outside the checkout')
    parser.add_argument('--godot', type=Path, help='Exact pinned Linux Godot executable')
    parser.add_argument('--verify-only', action='store_true', help='Verify bytes offline without Godot or output writes')
    args = parser.parse_args()
    try:
        repo = args.repo.resolve()
        engine = args.godot
        if not args.verify_only:
            need(args.out is not None, 'Set --out to a fresh directory')
            engine = engine or shutil.which('godot')
            need(engine is not None, 'Specify the pinned Godot executable with --godot')
        engine = Path(engine).resolve() if engine is not None else None
        actions, plan, fixture, audit = verify_pins(repo, engine)
        reference, measured_pair = verify_measurement(actions, audit)
        if args.verify_only:
            print(json.dumps({'status': 'verified', 'revision': REVISION, 'fixture_sha256': digest(fixture),
                              'compared': measured_pair}, sort_keys=True))
            return 0
        return reproduce(repo, args.out.resolve(), engine, actions, plan, fixture, audit, reference, measured_pair)
    except ERRORS as error:
        parser.exit(2, f'Reproduction incomplete: {str(error) or "Interrupted"}\n')


if __name__ == '__main__':
    raise SystemExit(main())
