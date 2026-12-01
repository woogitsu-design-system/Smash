#!/usr/bin/env python3
"""Verify the frozen 113/9106 opening-sweep archive without running Godot."""

import argparse
from hashlib import file_digest, sha256
import json
from math import isfinite
import os
from pathlib import Path
import re
import runpy
import struct
import subprocess

ARCHIVE = Path(__file__).resolve().parent
REVISION = 'f2dcdbbe78d27f37d02a8764a4d258c64473bc83'
TREE = '1c0ecead32f817ebd18c7e21305af3485b6d6689'
FIRST = 'c14a6b67b7a6272bc5483ee0aa4c01454ad69d05'
FIRST_TREE = 'a5d5559ec6573599af95c855c384b48971eb1bf6'
FREEZE = '44f6b0c643bc9800163a098cb4d085dcd6fc38dd0f3060f7056f489bed8efdd5'
LAUNCHER = '71ae7483daf0ec1c6aab4e10732421eeb7ec737a99c3a54d9481fb2d5a35fcc7'
MEASURED = {
    'run/terminal.json': 'e0eb4b7d512a118fe31ef52e4d0680ce4d9a07c94b73367867278af3ee712033',
    'run/preflight.json': '4b51b40480012fda907876bbfd77cdcc761034f2abc961062b7945beb25302d6',
    'audit.stdout.json': '6606d7958ce6dd33a2358783026c7a46afb0ffd8f2fd9d08506b5edeeebcecde',
}
ORIGINAL_RUN = Path('/workspace/work/108-f5-opening-launcher/run-1')
XDG = ['XDG_DATA_HOME', 'XDG_CACHE_HOME', 'XDG_CONFIG_HOME']
NAME = 'level_9106.json'


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def pinned(path, expected):
    need(path.is_file() and not path.is_symlink(), f'Pinned regular file is missing: {path}')
    with path.open('rb') as stream:
        actual = file_digest(stream, 'sha256').hexdigest()
    need(actual == expected, f'Pinned SHA-256 differs: {path}')
    return path


def pairs(path):
    for line in path.read_text().splitlines():
        yield line.split(maxsplit=1)


def git(repo, *args):
    return subprocess.check_output(['git', '--no-optional-locks', '-C', str(repo), *args])


def blob(repo, path):
    return git(repo, 'show', f'{REVISION}:{path}')


def verify_changes(repo, parent, commit, expected):
    changes = git(repo, 'diff', '--name-status', '--no-renames', '-z', parent, commit).decode().split('\0')[:-1]
    need(len(changes) % 2 == 0 and dict(zip(changes[1::2], changes[::2])) ==
         {path: ref['status'] for path, ref in expected.items()}, 'Merged change scope differs')
    for path, ref in expected.items():
        entry = git(repo, 'ls-tree', '-z', commit, '--', path).decode().removesuffix('\0')
        actual = sha256(git(repo, 'show', f'{commit}:{path}')).hexdigest()
        need(entry == f"{ref['mode']} blob {ref['blob']}\t{path}" and actual == ref['sha256'],
             f'Merged Git blob differs: {path}')


def verify_source(repo, source, pre):
    common = source['reviewed_common_105_base']
    reviews = source['reviewed_pull_requests']
    earlier, later = (reviews[pr]['changed_files'] for pr in ('106', '107'))
    need(git(repo, 'rev-parse', f'{REVISION}^{{tree}}').decode().strip() == TREE == pre['tree']
         and git(repo, 'rev-parse', f'{FIRST}^{{tree}}').decode().strip() == FIRST_TREE == reviews['106']['tree']
         and git(repo, 'show', '-s', '--format=%P', REVISION).decode().split() == [FIRST]
         and git(repo, 'show', '-s', '--format=%P', FIRST).decode().split() == [common]
         and pre['merged_source'] == {'106': {'revision': FIRST, 'tree': FIRST_TREE},
                                       '107': {'revision': REVISION, 'tree': TREE}}
         and not earlier.keys() & later.keys(), 'Merged runtime ancestry or tree differs')
    verify_changes(repo, common, FIRST, earlier)
    verify_changes(repo, FIRST, REVISION, later)
    verify_changes(repo, common, REVISION, earlier | later)
    for review in reviews.values():
        need(review['parent'] == common, 'Frozen reviewed heads do not share the #105 parent')
    need(not git(repo, 'diff', '--name-only', source['historical_benchmark_revision'], REVISION, '--',
                 *source['protected_paths']), 'Protected historical runtime differs')
    for path, expected in source['pinned_files'].items():
        need(sha256(blob(repo, path)).hexdigest() == expected, f'Pinned runtime blob differs: {path}')


def verify_history(plan, decode):
    boards = []
    controls = plan['controls']
    for arm in plan['order']:
        refs = plan['fixtures'][arm]
        raw = {key: (ARCHIVE / spec['path']).read_bytes() for key, spec in refs.items() if 'path' in spec}
        board = decode(raw[NAME])
        boards.append(board)
        need(board['id'] == plan['level'] and len(board['products']) == controls['object_count']
             and board['goal']['required'] == controls['ordinary_required']
             and board['goal']['type'] == controls['ordinary_goal_type'], f'{arm} historical fixture differs')
        result = decode(raw['result.json'])
        profile = refs['historical_profile']
        lines = [line for line in raw['profile.log'].decode().splitlines() if line.startswith('PROFILE ')]
        match = re.search(r'removed-after-shot=(\[[^]]*\]) +\((\d+) sims,', lines[0]) if len(lines) == 1 else None
        need(match and decode(match[1]) == result['profile'] == profile['counts'] and int(match[2]) == profile['simulations']
             and result['failed_filter'] == profile['terminal_filter'] and result['long_settle_passed'] is True,
             f'{arm} historical profile or terminal result differs')
        for filename, duration in (('settle.log', '3.5'), ('settle20.log', '20.0')):
            expected = (f'PASS level {plan["level"]} stability: 34 objects, {duration} s, '
                        'max move h=4.1 mm v=0.6 mm, max tilt 0.14 deg, removed=0 damaged=0 state=READY')
            need(expected in raw[filename].decode().splitlines(), f'{arm} historical stability record differs')
    ordinary, exhaustive = boards
    left, right = ordinary['products'], exhaustive['products']
    delta = plan['placement_difference']
    changes = [(a, b) for a, b in zip(left, right, strict=True) if a != b]
    need(ordinary | {'products': right} == exhaustive and len(changes) == 1,
         'Frozen geometries differ outside one placement')
    a, b = changes[0]
    need(a['id'] == delta['item_id'] and a['position'] == delta['ordinary']
         and b['position'] == delta['exhaustive'] and a | {'position': b['position']} == b,
         'Frozen placement change differs')


def verify_native(plan, pre, terminal):
    run = ARCHIVE / 'run'
    need(pre['revision'] == REVISION and pre['tree'] == TREE and pre['launcher_manifest_sha256'] == LAUNCHER
         and pre['engine_sha256'] == plan['engine']['sha256'], 'Measured source or engine receipt differs')
    ci = pre['ci']
    need(ci['headSha'] == REVISION and ci['event'] == 'push' and ci['headBranch'] == 'main'
         and ci['databaseId'] == 46575025323 and ci['conclusion'] == 'success'
         and {job['name'] for job in ci['jobs'] if job['status'] == 'completed' and job['conclusion'] == 'success'}
         == {'Import + headless tests', 'Android debug APK'}, 'Measured final-main CI provenance differs')
    for arm, row in terminal['arms'].items():
        if row['status'] != 'complete':
            continue
        folder = run / arm
        origin = ORIGINAL_RUN / arm
        native = row['native']
        xdg = native['user_data_environment']
        home = Path(xdg['XDG_DATA_HOME']).parent
        need(xdg.keys() == set(XDG) and home.parent == origin and home.name.startswith('.probe-userdata-')
             and all(Path(xdg[key]) == home / key.split('_')[1].lower() for key in XDG)
             and not (folder / home.name).exists() and not (folder / home.name).is_symlink()
             and type(native['wall_s']) in (int, float) and isfinite(native['wall_s']) and native['wall_s'] >= 0,
             f'{arm} private XDG receipt differs')
        side = json.loads((folder / 'fixture.json').read_bytes())
        need(side['source'] == str(origin / NAME) and side['path'] == f"{pre['sandbox']}/tests/gameplay/levels/{NAME}"
             and row['cleanup']['private_files_verified'] == terminal['private_files_verified'] > 0,
             f'{arm} private fixture/restoration receipt differs')


def verify(repo, engine):
    freeze = pinned(ARCHIVE / 'freeze.sha256', FREEZE)
    for expected, name in pairs(freeze):
        pinned(ARCHIVE / name, expected)
    for name, expected in MEASURED.items():
        pinned(ARCHIVE / name, expected)
    launcher = pinned(ARCHIVE / 'launcher.sha256', LAUNCHER)
    for expected, name in pairs(launcher):
        basename = Path(name).name
        if basename in {'run-stock.py', 'run-full.py'}:
            path = f'docs/verification/alpine_prefix_policy_ablation/launch/{basename}'
            need(sha256(blob(repo, path)).hexdigest() == expected, f'Historical launcher dependency differs: {name}')
        elif basename == 'staged_full_solver.py':
            need(sha256(blob(repo, 'tools/verification/staged_full_solver.py')).hexdigest() == expected,
                 'Historical staged execution helper differs')
        elif basename in {'check.py', 'freeze.sha256'}:
            pinned(ARCHIVE / basename, expected)

    checker = runpy.run_path(str(ARCHIVE / 'check.py'))
    decode = checker['decode']
    checker['audit'].__globals__['FROZEN'] = ARCHIVE
    plan = decode((ARCHIVE / 'plan.json').read_bytes())
    pre = decode((ARCHIVE / 'run/preflight.json').read_bytes())
    terminal = decode((ARCHIVE / 'run/terminal.json').read_bytes())
    verify_source(repo, plan['source'], pre)
    verify_history(plan, decode)
    verify_native(plan, pre, terminal)
    if engine is not None:
        need(os.access(engine, os.X_OK), 'Pinned executable is not accessible')
        pinned(engine, plan['engine']['sha256'])
    observed = checker['audit'](ARCHIVE / 'run')
    need(observed == decode((ARCHIVE / 'audit.stdout.json').read_bytes()), 'Archived independent observations differ')
    return plan, checker, observed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, type=Path, help='Git checkout containing measured #107 and its history')
    parser.add_argument('--godot', type=Path, help='Optional exact Linux executable hash check, without executing it')
    parser.add_argument('--probe-log', type=Path, help='Classify one optional fresh stock log after archive verification')
    parser.add_argument('--arm', choices=('ordinary', 'exhaustive'))
    parser.add_argument('--native-exit', type=int)
    args = parser.parse_args()
    try:
        extra = (args.probe_log, args.arm, args.native_exit)
        need(all(value is None for value in extra) or all(value is not None for value in extra),
             'Provide --probe-log, --arm and --native-exit together')
        engine = args.godot.resolve() if args.godot else None
        plan, checker, observed = verify(args.repo.resolve(), engine)
        if args.probe_log is not None:
            fixture_sha = plan['fixtures'][args.arm][NAME]['sha256']
            observed = checker['classify'](args.probe_log.read_bytes(), args.native_exit, fixture_sha, plan, args.arm)
        print(json.dumps(observed, sort_keys=True))
    except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError, struct.error,
            subprocess.SubprocessError) as error:
        parser.exit(2, f'Verification incomplete: {error}\n')


if __name__ == '__main__':
    main()
