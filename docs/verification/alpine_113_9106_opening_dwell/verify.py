#!/usr/bin/env python3
"""Verify the frozen 113/9106 opening dwell capture without running Godot."""

import argparse
from hashlib import file_digest, sha256
import os
from pathlib import Path
import runpy
import struct
import subprocess
import json

ARCHIVE = Path(__file__).resolve().parent
REVISION = '1f5225dc4ff6be636fe1f33dfca4d4114e0b7fcc'
TREE = '19b9b4e6411658ae7169970d088504d464d3cdc5'
PARENT = 'f2dcdbbe78d27f37d02a8764a4d258c64473bc83'
ORIGINAL_RUN = Path('/workspace/work/109-opening-dwell-launcher/run-1')
LAUNCHER = 'f41be5f238c32544468bb324998d8294db7862b6975a861683807e3c751253ec'
MEASURED = {
    'run/terminal.json': 'af22e038e8e7da02469ae72406541430bc5fe8409dad3e82c0dfe2d37a6c0375',
    'run/preflight.json': '8a7a17f3ddd24ea86617bb11e78f3cf6dbb923a72d71d211b513a0d20a6970fd',
    'audit.stdout.json': '5cb34805a019947aee3a1cddca66a1160a5af3ee2a96a3130ba6feff97613854',
}
OBSERVER = 'probe_first_shot_dwell.gd'
STOCK = 'tools/gameplay/probe_first_shot.gd'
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
         and pre['parent'] == PARENT == source['measured_108_runtime_revision']
         and git(repo, 'show', '-s', '--format=%P', REVISION).decode().split() == [PARENT]
         and git(repo, 'rev-parse', f'{PARENT}^{{tree}}').decode().strip() == source['measured_108_runtime_tree']
         and not git(repo, 'diff', '--name-only', PARENT, REVISION, '--', '.', ':!docs')
         and not git(repo, 'diff', '--name-only', PARENT, REVISION, '--', *source['protected_paths']),
         'Measured #108 ancestry, tree or protected runtime differs')
    for path, expected in source['pinned_files'].items():
        need(sha256(blob(repo, path)).hexdigest() == expected, f'Pinned runtime blob differs: {path}')
    prior_archive = 'docs/verification/alpine_113_9106_opening_sweep'
    prior = {
        FIXTURE: f'run/ordinary/{FIXTURE}',
        '108-ordinary-probe.log': 'run/ordinary/probe.log',
        '108-ordinary-receipt.json': 'run/ordinary/receipt.json',
        '108-terminal.json': 'run/terminal.json',
        'historical-stock-profile.log': 'inputs/ordinary/profile.log',
    }
    for name, old_path in prior.items():
        ref = plan['inputs'][name]
        original = pinned(ARCHIVE / ref['path'], ref['sha256']).read_bytes()
        need(original == blob(repo, f'{prior_archive}/{old_path}'), f'Published #108 input differs: {name}')
    ci = pre['ci']
    jobs = ci['jobs']
    need(ci['databaseId'] == 46576981799 and ci['headSha'] == REVISION and ci['event'] == 'push'
         and ci['headBranch'] == 'main' and ci['status'] == 'completed' and ci['conclusion'] == 'success'
         and len(jobs) == 2 and
         {job['name'] for job in jobs if job['status'] == 'completed' and job['conclusion'] == 'success'}
         == {'Import + headless tests', 'Android debug APK'}, 'Exact final-main CI provenance differs')


def verify_launcher(repo, pre):
    manifest = pinned(ARCHIVE / 'launcher.sha256', LAUNCHER)
    pins = {}
    local = {'check.py': 'check.py', OBSERVER: f'run/observer/{OBSERVER}',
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
    need(set(pins) == local.keys() | reuse.keys() | {'run-dwell.py'}, 'Launcher manifest membership differs')
    observer = pre['observer']
    need(pre['launcher_manifest_sha256'] == LAUNCHER and pre['checker_sha256'] == pins['check.py']
         and observer['sha256'] == pins[OBSERVER]
         and observer['reverse_patch_sha256'] == pins['remove-observer.patch']
         and observer['resource'] == f'res://tools/gameplay/{OBSERVER}', 'Measured launcher or observer identity differs')
    inverse = subprocess.check_output(['patch', '--silent', '--fuzz=0', '--reject-file=-', '-o', '-',
                                       str(ARCHIVE / local[OBSERVER]), str(ARCHIVE / 'remove-observer.patch')])
    need(inverse == blob(repo, STOCK), 'Removing the observation code does not reproduce the stock probe')
    return pins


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
                    '<private-observer-script>': pre['observer']['resource']}
    command = plan['command']
    need(native['argv'] == [replacements.get(arg, arg) for arg in command['argv']]
         and native['timeout_s'] == command['timeout_s'] and native['environment'] == command['environment']
         and native['cleared_environment'] == command['clear_env_prefixes'] + command['clear_env_names']
         and native['raw_log_sha256'] == hashes['probe.log'], 'Measured native command or raw log differs')
    if terminal['status'] != 'complete':
        need(terminal['status'] == 'incomplete' and terminal['exit'] == 2 and terminal.get('error'),
             'Invalid incomplete terminal disposition')
        return terminal
    need(native['quiet_before'] is native['quiet_after'] is True
         and type(native['wall_s']) in (int, float) and 0 <= native['wall_s'] < float('inf'),
         'Measured quiet or duration receipt differs')
    fixture_sha, observer_sha = pre['fixture_sha256'], pre['observer']['sha256']
    need(hashes[FIXTURE] == fixture_sha and hashes[f'observer/{OBSERVER}'] == observer_sha
         and all(native[f'{phase}_sha256_{moment}'] == value for phase, value in
                 (('fixture', fixture_sha), ('observer', observer_sha)) for moment in ('before', 'after')),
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
         all(cleanup[key] is True for key in ('fixture_absent', 'shadow_absent', 'observer_absent',
                                              'observer_uid_absent', 'user_data_removed', 'quiet')),
         'Measured private restoration differs')
    for endpoint, source, resource, value in (
        ('fixture.json', FIXTURE, f'tests/gameplay/levels/{FIXTURE}', fixture_sha),
        ('observer/fixture.json', f'observer/{OBSERVER}', f'tools/gameplay/{OBSERVER}', observer_sha),
    ):
        side = checker['decode']((run / endpoint).read_bytes())
        need(side == {'source': str(ORIGINAL_RUN / source), 'path': f"{pre['sandbox']}/{resource}",
                      'installed_sha256': value, 'previous_sha256': None, 'restored': True},
             f'Measured ownership differs: {endpoint}')
    independent = checker['analyze']((run / 'probe.log').read_bytes(), native['exit'], plan)
    need(independent == terminal['analysis'] == checker['decode']((ARCHIVE / 'audit.stdout.json').read_bytes())
         and terminal['exit'] == 0, 'Archived independent observation differs')
    return independent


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
    parser.add_argument('--repo', required=True, type=Path, help='Git checkout containing measured #108 and its history')
    parser.add_argument('--godot', type=Path, help='Optional exact executable SHA-256 check, without executing it')
    parser.add_argument('--log', type=Path, help='Analyze a fresh native observer log after archive verification')
    parser.add_argument('--native-exit', type=int)
    args = parser.parse_args()
    try:
        need((args.log is None) == (args.native_exit is None), 'Provide --log and --native-exit together')
        checker, plan, observed = verify(args.repo.resolve(), args.godot.resolve() if args.godot else None)
        if args.log is not None:
            observed = checker['analyze'](args.log.read_bytes(), args.native_exit, plan)
        print(json.dumps(observed, sort_keys=True))
    except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError, struct.error,
            subprocess.SubprocessError) as error:
        parser.exit(2, f'Verification incomplete: {error}\n')


if __name__ == '__main__':
    main()
