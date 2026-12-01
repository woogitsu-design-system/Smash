#!/usr/bin/env python3
"""Verify the frozen 113/9106 first-depth profile capture without running Godot."""

import argparse
from hashlib import file_digest, sha256
import json
import os
import re
from pathlib import Path
import runpy
import struct
import subprocess

ARCHIVE = Path(__file__).resolve().parent
REVISION = 'ecda0d640072ab95a45cdf6b59129015d32a3ea7'
TREE = '655420909beb29347161e50e499655721719b0bd'
PARENT = '1f5225dc4ff6be636fe1f33dfca4d4114e0b7fcc'
ORIGINAL_RUN = Path('/workspace/work/110-opening-profile-launcher/run-1')
LAUNCHER = 'ecec883e2212aba09f148a7e5ccbd462d3efbc70758cd4d1e82aec9eac89fb57'
MEASURED = {
    'run/terminal.json': '1ef33b0276a4441b3bfe65bcb18b44d081d8a08a2bf3edd471f5a42c4dc5f5a9',
    'run/preflight.json': '3d6b51f45e1fc9244dffc73de6fdfb78c323914d81e00cb646f0c6a66d2379ee',
    'audit.stdout.json': 'b00b1f2467631d124b87e80721101b5fe180d4ea5e667692476572579abccd41',
}
DRIVER = 'profile_observer.gd'
SOLVER = 'solver_observer.gd'
OBSERVERS = (DRIVER, SOLVER)
STOCK_SOLVER = 'tests/gameplay/support/solver.gd'
FIXTURE = 'level_9106.json'


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    need(path.is_file() and not path.is_symlink(), f'Pinned regular file is missing: {path}')
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def pinned(path, expected):
    need(digest(path) == expected, f'Pinned SHA-256 differs: {path}')
    return path


def git(repo, *args):
    return subprocess.check_output(['git', '--no-optional-locks', '-C', str(repo), *args])


def blob(repo, path):
    return git(repo, 'show', f'{REVISION}:{path}')


def verify_source(repo, plan, pre):
    source = plan['source']
    need(pre['revision'] == REVISION and pre['tree'] == TREE == git(repo, 'rev-parse', f'{REVISION}^{{tree}}').decode().strip()
         and pre['parent'] == PARENT == source['measured_109_runtime_revision']
         and git(repo, 'show', '-s', '--format=%P', REVISION).decode().split() == [PARENT]
         and git(repo, 'rev-parse', f'{PARENT}^{{tree}}').decode().strip() == source['measured_109_runtime_tree']
         and not git(repo, 'diff', '--name-only', PARENT, REVISION, '--', '.', ':!docs')
         and not git(repo, 'diff', '--name-only', PARENT, REVISION, '--', *source['protected_paths']),
         'Measured #109 ancestry, tree or protected runtime differs')
    for path, expected in source['pinned_files'].items():
        need(sha256(blob(repo, path)).hexdigest() == expected, f'Pinned runtime blob differs: {path}')
    history = [path for path in source['protected_paths'] if path != 'tests/gameplay/test_turntable.gd']
    need(not git(repo, 'diff', '--name-only', source['historical_stock_profile_revision'], REVISION, '--', *history),
         'Protected historical solver or runtime differs')
    sweep = 'docs/verification/alpine_113_9106_opening_sweep'
    dwell = 'docs/verification/alpine_113_9106_opening_dwell'
    prior = {
        FIXTURE: f'{dwell}/run/{FIXTURE}',
        '108-ordinary-probe.log': f'{sweep}/run/ordinary/probe.log',
        '109-ordinary-dwell.log': f'{dwell}/run/probe.log',
        '109-terminal.json': f'{dwell}/run/terminal.json',
        'historical-stock-profile.log': f'{sweep}/inputs/ordinary/profile.log',
    }
    for name, old_path in prior.items():
        ref = plan['inputs'][name]
        original = pinned(ARCHIVE / ref['path'], ref['sha256']).read_bytes()
        need(original == blob(repo, old_path), f'Published comparator input differs: {name}')
    ci = pre['ci']
    jobs = ci['jobs']
    need(ci['databaseId'] == 46578877011 and ci['headSha'] == REVISION and ci['event'] == 'push'
         and ci['headBranch'] == 'main' and ci['status'] == 'completed' and ci['conclusion'] == 'success'
         and len(jobs) == 2 and
         {job['name'] for job in jobs if job['status'] == 'completed' and job['conclusion'] == 'success'}
         == {'Import + headless tests', 'Android debug APK'}, 'Exact final-main CI provenance differs')


def verify_launcher(repo, pre):
    manifest = pinned(ARCHIVE / 'launcher.sha256', LAUNCHER)
    pins = {}
    local = {'check.py': 'check.py', **{name: f'run/observer/{name}' for name in OBSERVERS},
             'remove-observer.patch': 'remove-observer.patch', 'freeze-candidate.sha256': 'freeze-candidate.sha256'}
    reuse = {name: f'docs/verification/alpine_prefix_policy_ablation/launch/{name}' for name in ('run-stock.py', 'run-full.py')}
    reuse['staged_full_solver.py'] = 'tools/verification/staged_full_solver.py'
    for line in manifest.read_text().splitlines():
        expected, source = line.split(maxsplit=1)
        name = Path(source).name
        need(name not in pins, f'Duplicate launcher pin: {name}')
        pins[name] = expected
        if name in local:
            pinned(ARCHIVE / local[name], expected)
        elif name in reuse:
            need(sha256(blob(repo, reuse[name])).hexdigest() == expected, f'Historical launcher dependency differs: {name}')
    need(set(pins) == local.keys() | reuse.keys() | {'run-profile.py'}, 'Launcher manifest membership differs')
    observers = pre['observers']
    need(pre['launcher_manifest_sha256'] == LAUNCHER and pre['checker_sha256'] == pins['check.py']
         and pre['reverse_patch_sha256'] == pins['remove-observer.patch']
         and observers.keys() == set(OBSERVERS)
         and all(row['sha256'] == pins[name] and row['resource'] == f'res://opening_profile_trace/{name}'
                 for name, row in observers.items()), 'Measured launcher or observer identity differs')
    inverse = subprocess.check_output(['patch', '--silent', '--fuzz=0', '--reject-file=-', '-o', '-',
                                       str(ARCHIVE / local[SOLVER]), str(ARCHIVE / 'remove-observer.patch')])
    need(inverse == blob(repo, STOCK_SOLVER), 'Removing the observation code does not reproduce the stock solver')


def verify_terminal(plan, pre, terminal, checker):
    run = ARCHIVE / 'run'
    items = list(run.rglob('*'))
    need(all(not path.is_symlink() and (path.is_dir() or path.is_file()) for path in items), 'Linked or special native artifact')
    hashes = {path.relative_to(run).as_posix(): digest(path) for path in items
              if path.is_file() and path.name != 'terminal.json'}
    need(hashes == terminal['artifact_sha256'], 'Raw native inventory differs')
    need(pre == terminal['preflight'] and pre['freeze_sha256'] == checker['FREEZE_SHA'] and pre['command'] == plan['command']
         and pre['engine_sha256'] == plan['engine']['sha256'] and pre['fixture_sha256'] == plan['fixture']['sha256'],
         'Measured preflight differs')
    native = terminal['native']
    replacements = {'<pinned-godot>': pre['engine'], '<private-project>': pre['sandbox'],
                    '<private-observer-script>': pre['observers'][DRIVER]['resource']}
    command = plan['command']
    need(native['argv'] == [replacements.get(arg, arg) for arg in command['argv']]
         and native['timeout_s'] == command['timeout_s'] and native['environment'] == command['environment']
         and native['cleared_environment'] == command['clear_env_prefixes'] + command['clear_env_names']
         and native['raw_log_sha256'] == hashes['profile.log'], 'Measured native command or raw log differs')
    if terminal['status'] != 'complete':
        need(terminal['status'] == 'incomplete' and terminal['exit'] == 2 and terminal.get('error'),
             'Invalid incomplete terminal disposition')
        return terminal
    need(native['quiet_before'] is native['quiet_after'] is True
         and type(native['wall_s']) in (int, float) and 0 <= native['wall_s'] < float('inf'),
         'Measured quiet or duration receipt differs')
    fixture_sha = pre['fixture_sha256']
    observers = {name: row['sha256'] for name, row in pre['observers'].items()}
    need(hashes[FIXTURE] == fixture_sha
         and all(hashes[f'observer/{name}'] == value for name, value in observers.items())
         and all(native[f'fixture_sha256_{moment}'] == fixture_sha
                 and native[f'observer_sha256_{moment}'] == observers for moment in ('before', 'after')),
         'Fixture or observer changed during native observation')
    xdg = native['user_data_environment']
    keys = {'XDG_DATA_HOME', 'XDG_CACHE_HOME', 'XDG_CONFIG_HOME'}
    phase_xdg = Path(xdg['XDG_DATA_HOME']).parent
    need(xdg.keys() == keys and phase_xdg.parent == ORIGINAL_RUN and phase_xdg.name.startswith('.probe-userdata-')
         and all(Path(xdg[key]) == phase_xdg / key.split('_')[1].lower() for key in keys)
         and not (run / phase_xdg.name).exists(), 'Measured XDG ownership differs')
    cleanup = terminal['cleanup']
    need(cleanup['status'] == 'complete' and type(cleanup['private_files_verified']) is int
         and cleanup['private_files_verified'] > 0 and
         all(cleanup[key] is True for key in ('fixture_absent', 'shadow_absent', 'observer_directory_absent', 'user_data_removed', 'quiet')),
         'Measured private restoration differs')
    custody = [('fixture.json', FIXTURE, f'tests/gameplay/levels/{FIXTURE}', fixture_sha)]
    for name, value in observers.items():
        receipt = f'observer/{Path(name).stem}/fixture.json'
        custody.append((receipt, f'observer/{name}', f'opening_profile_trace/{name}', value))
    for endpoint, source, resource, value in custody:
        side = checker['decode']((run / endpoint).read_bytes())
        need(side == {'source': str(ORIGINAL_RUN / source), 'path': f"{pre['sandbox']}/{resource}",
                      'installed_sha256': value, 'previous_sha256': None, 'restored': True},
             f'Measured ownership differs: {endpoint}')
    independent = checker['analyze']((run / 'profile.log').read_bytes(), native['exit'], plan)
    need(independent == terminal['analysis'] == checker['decode']((ARCHIVE / 'audit.stdout.json').read_bytes())
         and terminal['exit'] == 0, 'Archived independent observation differs')
    return independent


def post_run_comparison(checker):
    read_marker = checker['marker']
    archived = (ARCHIVE / 'inputs/109-ordinary-dwell.log').read_text().splitlines()
    native = (ARCHIVE / 'run/profile.log').read_text().splitlines()
    earlier = read_marker(archived, 'FIRST_SHOT_DWELL ')['rows']
    fresh = read_marker(native, 'FIRST_DEPTH_PROFILE ')
    native_rows = fresh['candidates']

    def order(rows):
        need([row['ordinal'] for row in rows] == list(range(1, len(rows) + 1)), 'Candidate order is not contiguous')
        return b''.join(bytes.fromhex(checker['aim_bits'](row['aim'])) for row in rows)

    earlier_bytes, fresh_bytes = order(earlier), order(native_rows)
    text = (ARCHIVE / 'inputs/historical-stock-profile.log').read_text()
    old = re.findall(r'^ *after shot 1 left on the table: (.+)$', text, flags=re.MULTILINE)
    need(len(old) == 1, 'Expected one historical first-depth roster')
    prior_roster = old[0].split()
    current_roster = fresh['profile_left'][0]
    return {
        'candidate_order_109_vs_110': {
            'same_exact_order': earlier_bytes == fresh_bytes,
            '109_count': len(earlier), '110_count': len(native_rows),
            '109_ordered_aim_sha256': sha256(earlier_bytes).hexdigest(),
            '110_ordered_aim_sha256': sha256(fresh_bytes).hexdigest(),
            'encoding': 'concatenated ordered big-endian binary32 XYZ triples',
            '108_and_historical_stock_full_order_available': False,
        },
        'first_depth_profile_left_vs_historical_stock': {
            'historical_count': len(prior_roster), '110_count': len(current_roster),
            'same_ordered_tokens': prior_roster == current_roster,
        },
    }


def verify(repo, engine):
    for name, expected in MEASURED.items():
        pinned(ARCHIVE / name, expected)
    preflight_path = ARCHIVE / 'run/preflight.json'
    pre = json.loads(preflight_path.read_bytes())
    verify_launcher(repo, pre)
    checker = runpy.run_path(str(ARCHIVE / 'check.py'))
    checker['checked_plan'].__globals__['FROZEN'] = ARCHIVE
    plan = checker['checked_plan']()
    verify_source(repo, plan, pre)
    if engine is not None:
        need(os.access(engine, os.X_OK), 'Pinned executable is not accessible')
        pinned(engine, plan['engine']['sha256'])
    terminal = checker['decode']((ARCHIVE / 'run/terminal.json').read_bytes())
    return checker, plan, verify_terminal(plan, pre, terminal, checker)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, type=Path, help='Git checkout containing measured #109 and its history')
    parser.add_argument('--godot', type=Path, help='Optional exact executable SHA-256 check, without executing it')
    parser.add_argument('--log', type=Path, help='Analyze a fresh native first-depth log after archive verification')
    parser.add_argument('--native-exit', type=int)
    args = parser.parse_args()
    try:
        need((args.log is None) == (args.native_exit is None), 'Provide --log and --native-exit together')
        checker, plan, observed = verify(args.repo.resolve(), args.godot.resolve() if args.godot else None)
        if args.log is not None:
            observed = checker['analyze'](args.log.read_bytes(), args.native_exit, plan)
        else:
            comparison = post_run_comparison(checker)
            need(comparison == checker['decode']((ARCHIVE / 'comparison.json').read_bytes()),
                 'Separately archived candidate order or roster comparison differs')
            observed |= {'post_run_comparison': comparison}
        print(json.dumps(observed, sort_keys=True))
    except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError, struct.error,
            subprocess.SubprocessError) as error:
        parser.exit(2, f'Verification incomplete: {error}\n')


if __name__ == '__main__':
    main()
