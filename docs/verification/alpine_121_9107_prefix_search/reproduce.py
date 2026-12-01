#!/usr/bin/env python3
"""Reproduce the frozen 121/9107 search in a fresh private Linux project."""

import argparse
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile

ARCHIVE = Path(__file__).resolve().parent
SOURCE = 'c9b6a33ae7e914bc146d5567c4a278d21b0441a1'
TREE = '5ffdc5cb4a614518991e14999c1e47dccf7ad28c'
FREEZE = 'b7a9819d8ac151eedd6a9e802044efe779ea5dc6b33fbc14af226d063486667b'
LAUNCH = {'prefix_search.gd': 'b072589795b17173588565bee11310a742c6fbb1c6d58904c141282ff68622ab',
          'run_prefix_search.gd': '5aad8237fd6e56719a00d55df9db1dec86d9eb29b873f2d9050cc14115001965',
          'check_run.py': '7f1d4fb9f2b662a1171c7266f60047f125a2d45278e75d94ec98a42ad854cf9b'}
PRIOR = 'docs/verification/alpine_121_9107_target_depth'
FIXTURE_NAME = 'level_9107.json'
ENGINE = '4.6.stable.official.89cea1439'
MEASURED = {'audit.stdout.json': '0b51f5d28716d986e7146a5385e194f2ff1b69328fedf618d9ea4fbe31d51746',
            'run/terminal.json': 'd036561659b013d0f5d8a15bb87bad6b71d35777820cd03239699c213ce5f17b',
            'run/search/solution_9107.json': '9ad69d53abbd03a40664930b619b62c2f993a9d19ef1bcdbc9d6b00e83db42df',
            'run/replay/replay.log': 'e5461a2b6a8f863363245fe887edbabd9a8d91003f0122160aea4a100d70a2b4'}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return sha256(raw).hexdigest()


def pinned(path, expected):
    raw = path.read_bytes()
    need(digest(raw) == expected, f'Hash differs: {path}')
    return raw


def git(repo, *args):
    return ['git', '-C', str(repo), *args]


def blob(repo, path):
    return subprocess.check_output(git(repo, 'show', f'{SOURCE}:{path}'))


def preflight(repo, engine):
    inputs = ARCHIVE / 'inputs'
    manifest = pinned(inputs / 'freeze.sha256', FREEZE)
    for row in manifest.decode().splitlines():
        expected, name = row.split(maxsplit=1)
        pinned(inputs / name, expected)
    for name, expected in LAUNCH.items():
        pinned(ARCHIVE / 'launch' / name, expected)
    plan, commands = (json.loads((inputs / f'{name}.json').read_bytes()) for name in ('plan', 'commands'))
    need(plan['source_revision'] == SOURCE and
         subprocess.check_output(git(repo, 'rev-parse', f'{SOURCE}^{{tree}}')).decode().strip() == TREE,
         'Exact archived source tree is unavailable')
    for row in (inputs / 'source.sha256').read_text().splitlines():
        expected, name = row.split(maxsplit=1)
        need(digest(blob(repo, name)) == expected, f'Pinned source differs: {name}')
    fixture = pinned(inputs / FIXTURE_NAME, plan['fixture']['sha256'])
    need(fixture == blob(repo, f'{PRIOR}/{FIXTURE_NAME}') ==
         blob(repo, 'docs/verification/alpine_heldout_f6_shadow/121/raw.json'), 'Archived fixture bytes differ')
    historic = plan['historical']
    names = {'manifest': 'SHA256SUMS', 'proof': 'beam3-offset1/solution_9107.json',
             'result': 'beam3-offset1/result.json', 'log': 'beam3-offset1/replay.log'}
    for key, name in names.items():
        need(digest(blob(repo, f'{PRIOR}/{name}')) == historic[key]['sha256'], f'Historical comparator differs: {name}')
    need(engine.is_file() and os.access(engine, os.X_OK), 'Pinned executable is not accessible')
    pinned(engine, plan['engine']['sha256'])
    readback = {name: pinned(ARCHIVE / name, expected) for name, expected in MEASURED.items()}
    audit = runpy.run_path(str(ARCHIVE / 'launch/check_run.py'))
    published = json.loads(readback['audit.stdout.json'])
    reference = published['fresh_replay']
    proof = json.loads(readback['run/search/solution_9107.json'])
    original = audit['replay_packet'](ARCHIVE / 'run/replay/replay.log', proof['shots'])
    need(published['terminal_sha256'] == MEASURED['run/terminal.json']
         and reference['proof_sha256'] == MEASURED['run/search/solution_9107.json']
         and reference['log_sha256'] == MEASURED['run/replay/replay.log']
         and all(reference[key] == value for key, value in original.items()), 'Published fresh replay readback differs')
    return plan, commands, fixture, audit, reference, readback['run/search/solution_9107.json']


def quiet_window():
    active = subprocess.check_output(['ps', '-eo', 'stat=,comm='], text=True).splitlines()
    need(not any(state[0] not in 'ZX' and name.casefold().startswith('godot')
                 for state, name in (line.split(maxsplit=1) for line in active if line.strip())),
         'Another Godot process is running')


def native(out, label, argv, ambient, options, timeout):
    quiet_window()
    log = out / f'{label}.log'
    with tempfile.TemporaryDirectory(prefix=f'.{label}-userdata-', dir=out) as directory:
        keys = ('XDG_CACHE_HOME', 'XDG_CONFIG_HOME', 'XDG_DATA_HOME')
        xdg = {key: str(Path(directory) / key) for key in keys}
        for path in xdg.values():
            Path(path).mkdir()
        with log.open('x') as stream:
            result = subprocess.run(argv, env=ambient | xdg | options, stdout=stream, stderr=subprocess.STDOUT,
                                    timeout=timeout)
    quiet_window()
    return {'argv': argv, 'environment': options, 'exit': result.returncode, 'timeout_s': timeout,
            'log_sha256': digest(log.read_bytes())}


def unpack_project(repo, project):
    project.mkdir()
    with subprocess.Popen(git(repo, 'archive', SOURCE), stdout=subprocess.PIPE) as archive:
        tar = subprocess.run(['tar', '-xf', '-', '-C', str(project)], stdin=archive.stdout)
        archive.stdout.close()
        need(archive.wait() == 0 and tar.returncode == 0, 'Could not materialize the pinned project')


def vacant(path):
    return not path.exists() and not path.is_symlink()


@contextmanager
def overlay(search_overlay):
    sidecars = [path.with_suffix('.gd.uid') for path in search_overlay]
    need(all(map(vacant, (*search_overlay, *sidecars))), 'Search overlay paths are occupied')
    try:
        for path, raw in search_overlay.items():
            need(path.parent.is_dir(), f'Unexpected overlay parent: {path.parent}')
            with path.open('xb') as stream:
                stream.write(raw)
        yield
    finally:
        for path in (*search_overlay, *sidecars):
            path.unlink(missing_ok=True)


def write(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2) + '\n')


def search_and_replay(out, project, engine, plan, commands, installed, shadow, fixture, ambient, terminal,
                      audit, reference, archived_proof, replay_only):
    report_file = out / 'search-report.json'
    proof = out / 'solution_9107.json'
    substitutions = {'<pinned-godot>': str(engine), '<private-project>': str(project),
                     '<absolute-fresh-search-report>': str(report_file), '<exact-proof>': str(proof)}

    def invoke(phase):
        config = commands[phase]
        argv = [substitutions.get(argument, argument) for argument in config['argv']]
        need(installed.read_bytes() == fixture and vacant(shadow), 'Installed fixture differs before phase')
        receipt = native(out, phase, argv, ambient, config['environment'], config['timeout_s'])
        terminal['native'][phase] = receipt
        need(installed.read_bytes() == fixture and vacant(shadow), 'Installed fixture differs after phase')
        return receipt['exit']

    if replay_only:
        with proof.open('xb') as stream:
            stream.write(archived_proof)
        archived_aims = audit['read'](proof)['shots']
        return replay_result(out, proof, archived_aims, None, invoke, audit, reference, terminal, archived_proof)

    overlays = {}
    for name in commands['overlay_paths']:
        path = project / name
        overlays[path] = pinned(ARCHIVE / 'launch' / path.name, LAUNCH[path.name])
    with overlay(overlays):
        search_exit = invoke('search')
        need(all(p.read_bytes() == raw for p, raw in overlays.items()), 'Search code changed during execution')
    need(all(vacant(path) and vacant(path.with_suffix('.gd.uid')) for path in overlays), 'Scratch search code was not removed')
    report = audit['read'](report_file)
    packet = audit['search_packet'](report)
    status = packet['status']
    lines = audit['native_lines'](out / 'search.log')
    need(search_exit == commands['search']['exit_status'][status]
         and [line for line in lines if line.startswith('PREFIX_SEARCH ')] == [f'PREFIX_SEARCH {status}'],
         'Search disposition or terminal marker differs')
    terminal['search'] = packet | {'report_sha256': digest(report_file.read_bytes()),
        'search_simulations': report['search_simulations']}
    if status == 'exhausted':
        return 'search_exhausted', 1
    need(status == 'provisional_win', f"Search incomplete: {report.get('error', '')}")
    write(proof, {'schema': 1, 'seed': plan['seed'], 'level': plan['level'], 'fixture_sha256': plan['fixture']['sha256'],
                  'required': plan['controls']['required'], 'three_star_max_shots': plan['controls']['three_star_cap'],
                  'source_report_sha256': terminal['search']['report_sha256'], 'shots': report['shots']})
    need(audit['aim_bits'](audit['read'](proof)['shots']) == packet['aim_f32_be_hex'], 'Exact aim order was altered')
    return replay_result(out, proof, report['shots'], packet['counts'], invoke, audit, reference, terminal, archived_proof)


def replay_result(out, proof, aims, provisional_counts, invoke, audit, reference, terminal, archived_proof):
    proof_raw = proof.read_bytes()
    need(invoke('replay') == 0 and proof.read_bytes() == proof_raw, 'Stock replay failed or proof changed')
    replay = audit['replay_packet'](out / 'replay.log', aims)
    archived_aims = json.loads(archived_proof)['shots']
    same_aims = audit['aim_bits'](aims) == audit['aim_bits'](archived_aims)
    terminal['replay'] = replay | {'proof_sha256': digest(proof_raw),
        'prefix_comparison': (audit['differences'](provisional_counts, replay['record']['removed'])
                              if provisional_counts is not None else None),
        'archived_comparison': {'classification_matches': replay['outcome'] == reference['outcome'],
                                'prefix_counts_match': replay['record']['removed'] == reference['record']['removed'],
                                'exact_aims_match': same_aims}}
    if replay['outcome'] == 'qualified_win':
        return 'verified_qualified_route', 0
    return 'provisional_replay_nonqualifying', 1


def reproduce(repo, out, engine, plan, commands, fixture, audit, reference, archived_proof, replay_only):
    need(not out.is_relative_to(repo) and not out.is_relative_to(ARCHIVE), 'Choose output outside the checkout and archive')
    out.mkdir()
    project = out / 'project'
    terminal = {'status': 'incomplete', 'exit': 2, 'revision': SOURCE, 'fixture_sha256': digest(fixture), 'native': {},
                'mode': 'archived_replay_only' if replay_only else 'fresh_search_and_conditional_replay'}
    ambient = {key: value for key, value in os.environ.items()
               if key not in commands['clear_env_names'] and not key.startswith(tuple(commands['clear_env_prefixes']))}
    installed, shadow = (project / commands[key] for key in ('sandbox_level_path', 'forbidden_shadow'))
    installed_owned = False
    try:
        quiet_window()
        need(subprocess.check_output([str(engine), '--version'], env=ambient, timeout=30).decode().strip() == ENGINE,
             'Pinned engine banner differs')
        unpack_project(repo, project)
        receipt = native(out, 'import', [str(engine), '--headless', '--path', str(project), '--import'], ambient, {}, 600)
        terminal['native']['import'] = receipt
        need(receipt['exit'] == 0 and (project / '.godot/imported').is_dir(), 'Private project import failed')
        index = json.loads((project / 'data/levels/index.json').read_bytes())
        need(not any(int(row['id']) == plan['level'] for row in index['levels'])
             and all(map(vacant, (installed, shadow))), 'Unexpected fixture or indexed campaign shadow')
        with installed.open('xb') as stream:
            installed_owned = True
            stream.write(fixture)
        terminal['status'], terminal['exit'] = search_and_replay(out, project, engine, plan, commands, installed,
                                                               shadow, fixture, ambient, terminal, audit, reference,
                                                               archived_proof, replay_only)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        terminal['error'] = str(error)
    finally:
        if installed_owned:
            installed.unlink(missing_ok=True)
        clear = [installed, shadow, *(project / name for name in commands['overlay_paths'])]
        terminal['cleanup'] = {'owned_overlays_absent': all(map(vacant, clear)), 'project_retained': True}
        if not terminal['cleanup']['owned_overlays_absent']:
            terminal['status'], terminal['exit'] = 'incomplete', 2
        write(out / 'terminal.json', terminal)
    print(terminal['status'])
    return terminal['exit']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, type=Path, help='Git checkout containing the pinned source commit')
    parser.add_argument('--out', type=Path, help='A new output directory outside the checkout')
    parser.add_argument('--godot', type=Path, help='Exact pinned Linux Godot executable, otherwise take PATH')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--verify-only', action='store_true', help='Verify bytes without starting Godot or creating output')
    mode.add_argument('--archived-replay-only', action='store_true', help='Replay the archived exact proof once without a new search')
    args = parser.parse_args()
    try:
        engine = args.godot or shutil.which('godot')
        need(engine is not None, 'Specify the pinned Godot executable with --godot')
        repo, engine = args.repo.resolve(), Path(engine).resolve()
        inputs = preflight(repo, engine)
        if args.verify_only:
            print('Exact fixture, comparator, command, source, overlay and engine hashes verified.')
            return 0
        need(args.out is not None, 'Set --out to a fresh directory')
        return reproduce(repo, args.out.resolve(), engine, *inputs, args.archived_replay_only)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(2, f'Reproduction incomplete: {error}\n')


if __name__ == '__main__':
    raise SystemExit(main())
