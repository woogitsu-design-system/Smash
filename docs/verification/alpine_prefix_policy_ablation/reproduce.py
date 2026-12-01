#!/usr/bin/env python3
"""Verify the frozen #102 archive or reproduce its four arms in a fresh Linux project."""

import argparse
from contextlib import contextmanager
from hashlib import file_digest as stream_digest, sha256
import json
from math import isfinite
import os
from pathlib import Path
import runpy
import shutil
import struct
import subprocess
import tempfile
import time

ARCHIVE = Path(__file__).resolve().parent
ORIGINAL_RUN = Path('/workspace/work/102-prefix-ablation-runner/run-1')
REVISION = '3fd80e9d41bb2cf69320cc648f12d00147f43248'
REVIEWED = 'e1547768a7387a922e6d0f35334e01329af0c98a'
TREE = 'aef8302207a20d0fd342fc6dfcf5b5b6988efc8a'
FREEZE = 'f5ccffbbf3d1cf18b44eec2c85cbba11431b2654f1955006baf967fef36d6978'
LAUNCHER = '7a7f4363c38ab8b9e411fe5f43ca3ec12f73a94ad3caad03bd1289d62043c684'
MEASURED = {
    'run/preflight.json': '5525515607b81834f280d45dc5174124b78515cdb85411a9bddac3437a2d80a1',
    'run/terminal.json': '3c38ba071c2988ebd4ee047fac357cb5cbdabc513e09798c66ed02ef5937b50e',
    'audit.stdout.json': '93ed0ca0b32630c3c0c1252251f2fe96f3dd53395c1018c7152df8465140e55f',
}
CLEARED = ('SOLVE_', 'LAB_', 'SS_', 'UI_', 'SNACK_', 'GODOT_')
XDG = ['XDG_DATA_HOME', 'XDG_CONFIG_HOME', 'XDG_CACHE_HOME']
ERRORS = (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, OverflowError,
          StopIteration, struct.error, subprocess.SubprocessError, KeyboardInterrupt)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return sha256(raw).hexdigest()


def file_digest(path):
    with path.open('rb') as stream:
        return stream_digest(stream, 'sha256').hexdigest()


def regular(path):
    return path.is_file() and not path.is_symlink()


def pinned(path, expected):
    need(regular(path) and file_digest(path) == expected, f'Pinned regular file differs: {path}')
    return path


def pairs(path):
    for line in path.read_text().splitlines():
        yield line.split(maxsplit=1)


def git(repo, *args):
    return ['git', '--no-optional-locks', '-C', str(repo), *args]


def git_text(repo, *args):
    return subprocess.check_output(git(repo, *args), text=True)


def blob(repo, path):
    return subprocess.check_output(git(repo, 'show', f'{REVISION}:{path}'))


def fixture_refs(value):
    if isinstance(value, dict):
        if {'path', 'location', 'sha256'} <= value.keys():
            yield value
        else:
            for child in value.values():
                yield from fixture_refs(child)
    elif isinstance(value, list):
        for child in value:
            yield from fixture_refs(child)


def portable_receipt(audit, folder, pre, case, slot, stage, destination, common):
    # The archived receipt's argv and XDG strings describe the original run.
    # Read the sealed log and proof from the current archive layout.
    archived = folder.is_relative_to(ARCHIVE / 'run')
    origin = ORIGINAL_RUN / slot if archived else folder
    old_dest = origin / destination.relative_to(folder)
    stage_dir = folder / stage
    log = stage_dir / f'{stage}.log'
    row = audit['read'](stage_dir / f'{stage}.native.json')
    policy = slot.rsplit('-', 1)[-1]
    fixture = case['fixture']['sha256']
    fields = audit['fields']
    fields(row, {'arm': slot, 'stage': stage, 'status': 'completed', 'prefix_policy': policy,
                 'argv': audit['phase_argv'](pre, case, policy, stage, old_dest, common),
                 'environment': pre['command_templates'][stage]['environment'],
                 'timeout_s': common[f'{stage}_timeout_s'], 'fixture_sha256': fixture,
                 'fixture_sha256_before': fixture, 'fixture_sha256_after': fixture,
                 'log_sha256': file_digest(log), 'quiet_before_native': True, 'quiet_after_native': True,
                 'user_data_removed': True, 'cleared_environment': [*CLEARED, 'PROFILE_LEFT']}, f'{slot} {stage} receipt')
    need(type(row['wall_s']) in (int, float) and isfinite(row['wall_s']) and row['wall_s'] >= 0,
         f'{slot} {stage}: invalid wall clock measurement')
    paths = row['user_data_environment']
    need(type(paths) is dict and paths.keys() == set(XDG), 'Private user-data keys differ')
    parents = {Path(path).parent for path in paths.values()}
    need(len(parents) == 1, 'XDG paths do not share one private parent')
    home, = parents
    need(home.parent == origin / stage and home.name.startswith(f'.{stage}-userdata-')
         and vacant(stage_dir / home.name)
         and all(Path(path) == home / key.split('_')[1].lower() for key, path in paths.items()),
         'XDG paths are not isolated or restored')
    hash_value = file_digest(destination)
    if stage == 'replay':
        fields(row, {'proof_sha256_before': hash_value, 'proof_sha256_after': hash_value, 'exit': 0}, 'stock proof')
    else:
        drivers = {name: x['sha256'] for name, x in pre['driver_files'].items()}
        fields(row, {'report_sha256': hash_value, 'driver_sha256_before': drivers,
                     'driver_sha256_after': drivers}, 'native search overlay')
    return row, audit['native_lines'](log, pre['engine_version'])


def verify_archive(repo, engine):
    inputs, launch = ARCHIVE / 'inputs', ARCHIVE / 'launch'
    pinned(inputs / 'freeze.sha256', FREEZE)
    for expected, name in pairs(inputs / 'freeze.sha256'):
        pinned(inputs / name, expected)
    pinned(launch / 'launcher.sha256', LAUNCHER)
    for expected, old_path in pairs(launch / 'launcher.sha256'):
        name = Path(old_path).name
        pinned((inputs if name == 'freeze.sha256' else launch) / name, expected)
    for name, expected in MEASURED.items():
        pinned(ARCHIVE / name, expected)

    need(git_text(repo, 'rev-parse', f'{REVISION}^{{tree}}').strip() == TREE, 'Recorded Git tree differs')
    audit = runpy.run_path(str(launch / 'check_run.py'))
    read = audit['read']
    plan = read(inputs / 'plan.json')
    source = plan['source']
    need(source['reviewed_101_candidate'] == REVIEWED and source['reviewed_candidate_tree'] == TREE,
         'Recorded reviewed tree differs')
    subprocess.run(git(repo, 'merge-base', '--is-ancestor', source['merged_base_at_freeze'], REVISION), check=True)
    if subprocess.run(git(repo, 'cat-file', '-e', f'{REVIEWED}^{{tree}}'), stderr=subprocess.DEVNULL).returncode == 0:
        need(git_text(repo, 'rev-parse', f'{REVIEWED}^{{tree}}').strip() == TREE, 'Available reviewed Git tree differs')

    def read_reference(ref):
        expected = ref['sha256']
        if ref['location'] == 'git':
            need(ref['revision'] == REVIEWED, 'Unexpected Git reference revision')
            raw = blob(repo, ref['path'])
        else:
            need(ref['location'] == 'scratch-relative-to-work' and len(expected) == 64, 'Unexpected scratch reference')
            raw = pinned(inputs / 'blobs' / expected, expected).read_bytes()
        need(digest(raw) == expected, f"Original input differs: {ref['path']}")
        return raw

    references = list(fixture_refs(plan))
    ref_map = read(inputs / 'reference-map.json')
    audit['fields'](ref_map, {'merged_revision': REVISION, 'reviewed_candidate': REVIEWED, 'tree': TREE,
                              'shared_base': source['merged_base_at_freeze']}, 'reference map provenance')
    encoded = lambda value: json.dumps(value, sort_keys=True)
    need(len(references) == 56 and
         sorted(map(encoded, references)) == sorted(encoded(row['frozen']) for row in ref_map['references']),
         'Frozen evidence inventory differs')
    for row in ref_map['references']:
        ref = row['frozen']
        if ref['location'] == 'git':
            expected_locator = {'location': 'git', 'path': ref['path'], 'revision': REVISION}
        else:
            expected_locator = {'location': 'archive-relative', 'path': f"inputs/blobs/{ref['sha256']}"}
        need(row['resolved'] == expected_locator, f"Archived evidence locator differs: {ref['path']}")
        read_reference(ref)
    if engine is not None:
        need(os.access(engine, os.X_OK), 'Pinned Linux Godot executable is not accessible')
        pinned(engine, plan['engine']['sha256'])

    run = ARCHIVE / 'run'
    pre = read(run / 'preflight.json')
    fields = audit['fields']
    fields(pre, {'revision': REVISION, 'tree': TREE, 'freeze_sha256': FREEZE, 'source_sha256':
                 {row['path']: row['sha256'] for row in source['anchor_blobs']},
                 'launcher_manifest_sha256': LAUNCHER, 'frozen_evidence_files': len(references),
                 'plan_sha256': file_digest(inputs / 'plan.json'), 'checker_sha256': file_digest(launch / 'check_run.py'),
                 'order': list(audit['ORDER']), 'engine_version': plan['engine']['version'],
                 'engine_sha256': plan['engine']['sha256'], 'common': plan['common'], 'replay': plan['replay']},
           'portable preflight')
    for name, row in pre['driver_files'].items():
        pinned(launch / name, row['sha256'])

    # Preserve the measured checker; adapt how it finds archived inputs and original receipt locators.
    globals_ = audit['audit'].__globals__
    globals_.update(WORK=ARCHIVE, PLAN=inputs, plan_source=read_reference)
    original_restore = audit['restore_arm']
    globals_.update(preflight_receipt=lambda _pre, *_: need(_pre == pre, 'Preflight changed during readback'),
                    restore_arm=lambda folder, _run, *args: original_restore(folder, ORIGINAL_RUN, *args),
                    full_receipt=lambda *args: portable_receipt(audit, *args))
    observed = audit['audit'](run)
    need(observed == read(ARCHIVE / 'audit.stdout.json'), 'Archived independent observations differ')
    _, cases = audit['load_plan']()
    return plan, pre, cases, audit, observed


def vacant(path):
    return not path.exists() and not path.is_symlink()


def quiet_window():
    rows = subprocess.check_output(['ps', '-eo', 'stat=,comm='], text=True).splitlines()
    need(not any(state[0] not in 'ZX' and name.casefold().startswith('godot')
                 for state, name in (line.split(maxsplit=1) for line in rows if line.strip())),
         'Another Godot process is running')


def native(directory, phase, argv, ambient, options, timeout, receipt, recheck):
    directory.mkdir()
    log = directory / f'{phase}.log'
    receipt.update(argv=argv, environment=options, exit=None, timeout_s=timeout, status='incomplete')
    home = None
    try:
        quiet_window()
        receipt['quiet_before_native'] = True
        recheck('before')
        with tempfile.TemporaryDirectory(prefix=f'.{phase}-userdata-', dir=directory) as home:
            xdg = {key: str(Path(home) / key.split('_')[1].lower()) for key in XDG}
            receipt['user_data_environment'] = xdg
            for path in xdg.values():
                Path(path).mkdir()
            with log.open('x') as stream:
                started = time.monotonic()
                try:
                    result = subprocess.run(argv, env=ambient | xdg | options, stdout=stream, stderr=subprocess.STDOUT,
                                            timeout=timeout)
                    receipt['exit'] = result.returncode
                except subprocess.TimeoutExpired:
                    receipt['exit'] = 'timeout'
                finally:
                    receipt['wall_s'] = round(time.monotonic() - started, 3)
        quiet_window()
        receipt['quiet_after_native'] = True
        recheck('after')
        if type(receipt['exit']) is int:
            receipt['status'] = 'completed'
        return receipt['exit']
    finally:
        receipt['log_sha256'] = file_digest(log) if regular(log) else None
        receipt['user_data_removed'] = home is None or vacant(Path(home))
        report = directory / 'report.json'
        if phase == 'search':
            receipt['report_sha256'] = file_digest(report) if regular(report) else None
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


def run_arm(slot, case, folder, project, engine, fixture, pre, audit, ambient, arm):
    policy = slot.rsplit('-', 1)[-1]
    fixture_sha, level = case['fixture']['sha256'], case['level']
    common = pre['common']
    folder.mkdir()
    target = project / f'tests/gameplay/levels/level_{level}.json'
    shadow = project / f'data/levels/level_{level}.json'
    paths = {project / spec['resource']: pinned(ARCHIVE / 'launch' / name, spec['sha256']).read_bytes()
             for name, spec in pre['driver_files'].items()}
    report = folder / 'search/report.json'
    proof = report.parent / f'solution_{level}.json'
    baseline = {project / name: value for name, value in pre['source_sha256'].items()}

    def invoke(phase):
        dest = report if phase == 'search' else proof
        config = pre['command_templates'][phase]
        replacements = {'<engine>': str(engine), '<sandbox>': str(project), '<level>': str(level),
                        '<fixture-sha256>': fixture_sha, '<report>': str(report), '<prefix-policy>': policy,
                        '<proof>': str(proof)}
        argv = [replacements.get(value, value) for value in config['argv']]
        need(argv == audit['phase_argv'](pre, case, policy, phase, dest, common), 'Unexpected native command template')
        receipt = {'arm': slot, 'stage': phase, 'prefix_policy': policy, 'fixture_sha256': fixture_sha,
                   'cleared_environment': [*CLEARED, 'PROFILE_LEFT']}
        arm['native'][phase] = receipt

        def recheck(moment):
            need(vacant(shadow), 'Campaign shadows the frozen private fixture')
            pinned(target, fixture_sha)
            pinned(engine, pre['engine_sha256'])
            for path, expected in baseline.items():
                pinned(path, expected)
            receipt[f'fixture_sha256_{moment}'] = fixture_sha
            if phase == 'search':
                for path, raw in paths.items():
                    pinned(path, digest(raw))
                receipt[f'driver_sha256_{moment}'] = {path.name: digest(raw) for path, raw in paths.items()}
            else:
                need(all(vacant(path) and vacant(path.with_suffix('.gd.uid')) for path in paths),
                     'Temporary search overlay remains during the stock replay')
                pinned(proof, arm['proof_sha256'])
                pinned(report, arm['report_sha256'])
                receipt[f'proof_sha256_{moment}'] = arm['proof_sha256']

        return native(folder / phase, phase, argv, ambient, config['environment'], config['timeout_s'], receipt, recheck)

    need(vacant(shadow), 'Campaign shadows the frozen private fixture')
    with install({target: fixture}):
        with install(paths, include_uids=True):
            search_exit = invoke('search')
        packet = audit['read'](report)
        search = audit['search_packet'](packet, case, policy, common)
        status = search['status']
        lines = audit['native_lines'](report.parent / 'search.log', pre['engine_version'])
        need(search_exit == audit['SEARCH_EXITS'][status] and
             [line for line in lines if line.startswith('PREFIX_SEARCH ')] == [f'PREFIX_SEARCH {status}'],
             'Native search disposition differs')
        need(status != 'incomplete', f"Native search incomplete: {packet.get('error', '')}")
        if status == 'provisional_win':
            arm['report_sha256'] = file_digest(report)
            write(proof, {'schema': 1, 'seed': case['seed'], 'level': level, 'fixture_sha256': fixture_sha,
                          'required': packet['required'], 'three_star_max_shots': packet['three_star_max_shots'],
                          'source_report_sha256': arm['report_sha256'], 'shots': packet['shots']})
            arm['proof_sha256'] = audit['proof_packet'](proof, report, search, case)
            need(invoke('replay') == 0, 'Independent stock replay did not complete')
        return audit['observe_arm'](folder, pre, case, slot, common)


def compare_reference(actual, archived, order):
    compared = {'by_arm': {}}
    for slot in order:
        current, earlier = actual[slot], archived['arms'][slot]
        entry = {'classification_matches': current['status'] == earlier['status']}
        if current.get('search') and earlier.get('search'):
            entry['search_simulations_match'] = current['search']['search_simulations'] == earlier['search']['search_simulations']
            entry['exact_aims_match'] = current['search']['aim_f32_be_hex'] == earlier['search']['aim_f32_be_hex']
            entry['search_counts_match'] = current['search']['counts'] == earlier['search']['counts']
        if current.get('fresh_replay') and earlier.get('fresh_replay'):
            entry['replay_counts_match'] = current['fresh_replay']['record']['removed'] == earlier['fresh_replay']['record']['removed']
        compared['by_arm'][slot] = entry
    return compared


def reproduce(repo, out, engine, plan, measured, cases, audit, archived):
    project_root = Path(git_text(repo, 'rev-parse', '--show-toplevel').strip()).resolve()
    need(not out.is_relative_to(project_root) and not out.is_relative_to(ARCHIVE),
         'Choose a new output directory outside the checkout and archive')
    out.mkdir()
    order = measured['order']
    terminal = {'status': 'incomplete', 'exit': 2, 'revision': REVISION, 'tree': TREE,
                'fixed_denominator': 2, 'selection_negatives': plan['cohort']['selection_negatives'],
                'order': order, 'arms': {}}
    ambient = {key: value for key, value in os.environ.items()
               if key != 'PROFILE_LEFT' and not key.startswith(CLEARED)}
    try:
        with tempfile.TemporaryDirectory(prefix='.project-', dir=out) as home:
            project = Path(home) / 'source'
            pre = measured | {'sandbox': str(project), 'engine': str(engine)}
            unpack_project(repo, project)
            terminal['preflight'] = pre

            def check_engine(_moment):
                pinned(engine, pre['engine_sha256'])

            version = native(out / 'version', 'version', [str(engine), '--version'],
                             ambient, {}, 30, {}, check_engine)
            need(version == 0 and (out / 'version/version.log').read_text().strip() == pre['engine_version'],
                 'Pinned engine banner differs')
            result = native(out / 'import', 'import', [str(engine), '--headless', '--path', str(project), '--import'],
                            ambient, {}, 600, {}, check_engine)
            audit['native_lines'](out / 'import/import.log', pre['engine_version'])
            need(result == 0 and (project / '.godot/imported').is_dir(), 'Private project import failed')

            (out / 'fixtures').mkdir()
            frozen = {}
            for board, case in cases.items():
                fixture = blob(repo, case['fixture']['path'])
                need(digest(fixture) == case['fixture']['sha256'], f'Fixture differs: {board}')
                with (out / 'fixtures' / f'{board}.json').open('xb') as stream:
                    stream.write(fixture)
                frozen[board] = fixture

            arms = terminal['arms']
            for slot in order:
                board = slot.rsplit('-', 1)[0]
                case = cases[board]
                progress = {'status': 'incomplete', 'native': {}}
                arms[slot] = progress
                try:
                    arms[slot] = run_arm(slot, case, out / slot, project, engine, frozen[board], pre, audit, ambient, progress)
                except ERRORS as error:
                    progress['error'] = str(error) or 'Interrupted'
                    if isinstance(error, KeyboardInterrupt):
                        raise
                quiet_window()
                pinned(engine, pre['engine_sha256'])
                for name, expected in pre['source_sha256'].items():
                    pinned(project / name, expected)
                owned = [project / directory / f'level_{row["level"]}.json'
                         for row in cases.values() for directory in ('tests/gameplay/levels', 'data/levels')]
                for row in pre['driver_files'].values():
                    path = project / row['resource']
                    owned.extend((path, path.with_suffix('.gd.uid')))
                need(all(map(vacant, owned)), 'Private arm inputs did not restore')
                need(not list((out / slot).rglob('.*-userdata-*')), 'Private XDG state remains')
    except ERRORS as error:
        terminal['error'] = str(error) or 'Interrupted'

    for slot in order:
        terminal['arms'].setdefault(slot, {'status': 'blocked', 'reason': terminal.get('error', 'Earlier arm incomplete')})
    terminal['pairs'] = audit['slot_summary'](terminal['arms'])
    terminal['archive_comparison'] = compare_reference(terminal['arms'], archived, order)
    terminal['archive_comparison']['pairs_match'] = terminal['pairs'] == archived['pairs']
    if 'incomplete' not in terminal['pairs'].values() and 'error' not in terminal:
        terminal.update(status='complete', exit=0)
    terminal['artifact_sha256'] = {p.relative_to(out).as_posix(): file_digest(p) for p in sorted(out.rglob('*')) if regular(p)}
    write(out / 'terminal.json', terminal)
    print(json.dumps(terminal, sort_keys=True))
    return terminal['exit']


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
        plan, pre, cases, audit, observed = verify_archive(repo, engine)
        if args.verify_only:
            print(json.dumps({'status': 'verified', 'revision': REVISION, 'pairs': observed['pairs'],
                              'artifact_count': observed['artifact_count'], 'reference_count': pre['frozen_evidence_files']},
                             sort_keys=True))
            return 0
        return reproduce(repo, args.out.resolve(), engine, plan, pre, cases, audit, observed)
    except ERRORS as error:
        parser.exit(2, f'Reproduction incomplete: {str(error) or "Interrupted"}\n')


if __name__ == '__main__':
    raise SystemExit(main())
