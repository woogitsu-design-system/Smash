#!/usr/bin/env python3
"""Verify the frozen 113/9106 solo opening replay without running Godot."""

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
REVISION = '642753f8c70b3b4055d24f38968fa7fe71d01105'
TREE = '8503d1da5fa81563e0cbf308a9088067ad39e6a0'
PARENT = 'ecda0d640072ab95a45cdf6b59129015d32a3ea7'
ORIGINAL_RUN = Path('/workspace/work/111-opening-solo-launcher/run-1')
LAUNCHER = '08e278c3667fd07a618c6a629742ee12185f835a58210fe629fdab7853c5fbb6'
MEASURED = {
    'run/terminal.json': '71d899fde9ad104465d670f28df06f2664c8abdac3e23a7c35873d0f38890404',
    'run/preflight.json': 'b159452f6da3332135ed6a8cf79bbf58da9ff9e28c66b75b89e3bcc7b91de02e',
    'audit.stdout.json': 'eb754113b37fefbc848f93cf775d519b6f030dedd57fffb598a8abfc36f35410',
}
OBSERVER = 'replay_opening_solo.gd'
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
         and pre['parent'] == PARENT == source['measured_110_runtime_revision']
         and git(repo, 'show', '-s', '--format=%P', REVISION).decode().split() == [PARENT]
         and git(repo, 'rev-parse', f'{PARENT}^{{tree}}').decode().strip() == source['measured_110_runtime_tree']
         and not git(repo, 'diff', '--name-only', PARENT, REVISION, '--', '.', ':!docs')
         and not git(repo, 'diff', '--name-only', PARENT, REVISION, '--', *source['protected_paths']),
         'Measured #110 ancestry, tree or protected runtime differs')
    for path, expected in source['pinned_files'].items():
        need(sha256(blob(repo, path)).hexdigest() == expected, f'Pinned runtime blob differs: {path}')
    sweep = 'docs/verification/alpine_113_9106_opening_sweep'
    dwell = 'docs/verification/alpine_113_9106_opening_dwell'
    depth = 'docs/verification/alpine_113_9106_first_depth'
    prior = {
        FIXTURE: f'{depth}/run/{FIXTURE}',
        '108-ordinary-probe.log': f'{sweep}/run/ordinary/probe.log',
        '109-ordinary-dwell.log': f'{dwell}/run/probe.log',
        '109-terminal.json': f'{dwell}/run/terminal.json',
        '110-first-depth.log': f'{depth}/run/profile.log',
        '110-terminal.json': f'{depth}/run/terminal.json',
        'historical-stock-profile.log': f'{sweep}/inputs/ordinary/profile.log',
    }
    for name, old_path in prior.items():
        ref = plan['inputs'][name]
        original = pinned(ARCHIVE / ref['path'], ref['sha256']).read_bytes()
        need(original == blob(repo, old_path), f'Published comparator input differs: {name}')
    ci = pre['ci']
    jobs = ci['jobs']
    need(ci['databaseId'] == 46580780919 and ci['headSha'] == REVISION and ci['event'] == 'push'
         and ci['headBranch'] == 'main' and ci['status'] == 'completed' and ci['conclusion'] == 'success'
         and len(jobs) == 2 and
         {job['name'] for job in jobs if job['status'] == 'completed' and job['conclusion'] == 'success'}
         == {'Import + headless tests', 'Android debug APK'}, 'Exact final-main CI provenance differs')


def verify_launcher(repo, pre):
    manifest = pinned(ARCHIVE / 'launcher.sha256', LAUNCHER)
    pins = {}
    local = {'check.py': 'check.py', OBSERVER: f'run/observer/{OBSERVER}',
             'freeze-candidate.sha256': 'freeze-candidate.sha256'}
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
    need(set(pins) == local.keys() | reuse.keys() | {'run-solo.py'}, 'Launcher manifest membership differs')
    observer = pre['observer']
    need(pre['launcher_manifest_sha256'] == LAUNCHER and pre['checker_sha256'] == pins['check.py']
         and observer['sha256'] == pins[OBSERVER]
         and observer['resource'] == f'res://tools/gameplay/{OBSERVER}', 'Measured launcher or observer identity differs')


def verify_adapter(plan, checker):
    driver = (ARCHIVE / 'run/observer' / OBSERVER).read_text()
    declaration = re.search(r'^const AIM := Vector3\(([^()]+)\)$', driver, flags=re.MULTILINE)
    checksum = re.search(r'^const AIM_F32_BE := "([0-9a-f]{24})"$', driver, flags=re.MULTILINE)
    proof = checker['decode']((ARCHIVE / plan['proof']['path']).read_bytes())
    point = [float(value) for value in declaration[1].split(',')] if declaration else []
    need(checksum and checker['aim_bits'](point) == checksum[1] == proof['ordered_aim_f32_be_hex'][0]
         and point == proof['shots'][0] and driver.count('await solver.replay(LEVEL, [AIM])') == 1
         and 'extends "res://tests/gameplay/support/solver.gd"' in driver, 'Archived adapter or embedded aim differs')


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
         and native['raw_log_sha256'] == hashes['replay.log'], 'Measured native command or raw log differs')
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
    need(xdg.keys() == keys and phase_xdg.parent == ORIGINAL_RUN and phase_xdg.name.startswith('.solo-userdata-')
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
    independent = checker['analyze']((run / 'replay.log').read_bytes(), native['exit'], plan)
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
    verify_adapter(plan, checker)
    if engine is not None:
        need(os.access(engine, os.X_OK), 'Pinned executable is not accessible')
        pinned(engine, plan['engine']['sha256'])
    terminal = checker['decode']((ARCHIVE / 'run/terminal.json').read_bytes())
    return checker, plan, verify_terminal(plan, pre, terminal, checker)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, type=Path, help='Git checkout containing measured #110 and its history')
    parser.add_argument('--godot', type=Path, help='Optional exact executable SHA-256 check, without executing it')
    parser.add_argument('--log', type=Path, help='Analyze a fresh native replay log after archive verification')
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
