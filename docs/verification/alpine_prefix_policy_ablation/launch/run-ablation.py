#!/usr/bin/env python3
"""Run the frozen same-driver Alpine prefix ablation, once in fixed order."""

import argparse
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import signal
import struct
import sys
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
REPO = WORK / 'Snack-smash'
FROZEN = WORK / '102-prefix-ablation-plan'
NATIVE = WORK / '102-prefix-ablation-native'
CHECKER = WORK / '102-prefix-ablation-audit/check_run.py'
STOCK = WORK / 'late-settle-preflight/run-stock.py'
BASE = WORK / '9102-opener-full-run/run-full.py'
HOST = REPO / 'tools/verification/prefix_full_solver.py'
ENGINE = WORK / 'toolchain/bin/Godot_v4.6-stable_linux.x86_64'
BOX = Path('/tmp/ssbox/lead')
REPLAY = 'tools/gameplay/gen/replay_progress.gd'
DRIVER = 'run_ablation_prefix_solver.gd'
DRIVERS = (DRIVER, 'ablation_prefix_solver.gd')
ORDER = ((105, 9103, 'off'), (105, 9103, 'on'), (109, 9105, 'on'), (109, 9105, 'off'))
FREEZE_SHA = 'f5ccffbbf3d1cf18b44eec2c85cbba11431b2654f1955006baf967fef36d6978'
STOCK_SHA = '11c0ef8f447bcfabc8fd276f7c5882b6bbd311fe04a5910bf9673841d570267a'
BASE_SHA = 'a30427192b7ed6c0db883b18c521693ec44ccc782df854271eb3b5d2dcce5af8'
STAGED = REPO / 'tools/verification/staged_full_solver.py'
ERRORS = (OSError, ValueError, TypeError, KeyError, OverflowError, RuntimeError, struct.error,
          subprocess.SubprocessError, KeyboardInterrupt)
POLICY = ('decreasing', 'opening', 'stall', 'early_win')
COMPLETE = {'exhausted', 'qualified', 'nonqualifying'}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def sha(path):
    with path.open('rb') as stream:
        h = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def vacant(path):
    return not path.exists() and not path.is_symlink()


def regular(path):
    return path.is_file() and not path.is_symlink()


def case_key(seed, level):
    return f'{seed}-{level}'


def arm_key(seed, level, policy):
    return f'{case_key(seed, level)}-{policy}'


def paths(level):
    name = f'level_{level}.json'
    return BOX / 'tests/gameplay/levels' / name, BOX / 'data/levels' / name


def overlays():
    return {name: BOX / 'tools/verification' / name for name in DRIVERS}


def pinned_blobs(node, git):
    """Verify historical references as identified in the prospective freeze."""
    if isinstance(node, dict):
        if node.get('location') == 'git':
            raw = git('show', f"{node['revision']}:{node['path']}")
            need(digest(raw) == node['sha256'], f"Historical Git bytes differ: {node['path']}")
            return 1
        if node.get('location') == 'scratch-relative-to-work':
            path = WORK / node['path']
            need(sha(path) == node['sha256'], f"Historical scratch bytes differ: {node['path']}")
            return 1
        return sum(pinned_blobs(value, git) for value in node.values())
    if isinstance(node, list):
        return sum(pinned_blobs(value, git) for value in node)
    return 0


def command_templates():
    shared = ['<engine>', '--headless', '--path', '<sandbox>', '--fixed-fps', '60', '-s']
    return {
        'search': {'argv': shared + [f'res://tools/verification/{DRIVER}', '--', '<level>', '5',
                                    '<fixture-sha256>', '<report>', '<prefix-policy>'],
                   'environment': {}, 'timeout_s': 900},
        'replay': {'argv': shared + [f'res://{REPLAY}', '--', '<level>', '<proof>'],
                   'environment': {'SOLVE_REAL': '1'}, 'timeout_s': 600},
    }


def check_source(pre, stock, *, protected=False):
    git = stock['git']
    need(git('rev-parse', 'HEAD').decode().strip() == pre['revision'] and not git('status', '--porcelain'),
         'Use the exact clean checked-out revision')
    need(git('rev-parse', 'HEAD^{tree}').decode().strip() == pre['tree'], 'Launch source tree changed')
    if protected:
        need(not git('diff', '--name-only', pre['reviewed_101_candidate'], pre['revision'], '--',
                     *pre['protected_paths'], *(pre['source_sha256'].keys())),
             'Launch revision changed reviewed runtime')
        for name, expected in pre['source_sha256'].items():
            need(digest(git('show', f"{pre['revision']}:{name}")) == expected, f'Pinned source differs: {name}')


def preflight(revision, manifest_sha, base, stock):
    manifest, freeze = HERE / 'launcher.sha256', FROZEN / 'freeze.sha256'
    need(sha(manifest) == manifest_sha and sha(freeze) == FREEZE_SHA, 'Launcher manifest or scientific freeze differs')
    launcher = base['pins'](manifest, HERE, sha)
    need(launcher.keys() == {Path(__file__).resolve(), freeze, CHECKER, STOCK, BASE, *(NATIVE / name for name in DRIVERS)},
         'Launcher manifest inventory differs')
    pins = base['pins'](freeze, FROZEN, sha)
    plan_path = FROZEN / 'plan.json'
    need(pins.keys() == {plan_path, FROZEN / 'method.md'}, 'Scientific freeze inventory differs')
    plan = base['decode'](plan_path.read_bytes())
    source = plan['source']
    candidate = source['reviewed_101_candidate']
    tree = source['reviewed_candidate_tree']
    git = stock['git']
    need(re.fullmatch(r'[0-9a-f]{40}', revision) and all(
        git('rev-parse', f'{commit}^{{tree}}').decode().strip() == tree for commit in (candidate, revision)
    ), 'Expected full launch revision and exact reviewed #101 tree')
    # A squash merge preserves the reviewed tree and original base without retaining the PR commit.
    for commit in (candidate, revision):
        git('merge-base', '--is-ancestor', source['merged_base_at_freeze'], commit)
    need(plan['order'] == [list(row) for row in ORDER] and plan['cohort']['eligible_slots'] == [[105, 9103], [109, 9105]]
         and tuple(plan['toggle']['qualification_search_guards']) == POLICY, 'Frozen cohort, ordering or toggle differs')
    evidence_count = pinned_blobs(plan, git)
    need(evidence_count == 56, 'Frozen historical evidence inventory differs')
    cases = {case_key(row['seed'], row['level']): {'seed': row['seed'], 'level': row['level'],
                                                  'fixture': row['fixture'], 'controls': row['controls']}
             for row in plan['cohort']['inventory'] if row['selected']}
    need(set(cases) == {'105-9103', '109-9105'}, 'Selected fixture pairs differ')
    source_sha = {item['path']: item['sha256'] for item in source['anchor_blobs']}
    active = shutil.which('godot')
    need(active is not None and Path(active).resolve() == ENGINE and sha(ENGINE) == plan['engine']['sha256']
         and os.access(ENGINE, os.X_OK), 'Activate the pinned Godot toolchain')
    need(vacant(HERE / 'run-1'), 'The single frozen series already exists')
    pre = {'revision': revision, 'tree': tree,
           'reviewed_101_candidate': candidate, 'protected_paths': source['protect'], 'source_sha256': source_sha,
           'launcher_manifest_sha256': manifest_sha, 'freeze_sha256': launcher[freeze], 'plan_sha256': pins[plan_path],
           'checker_sha256': launcher[CHECKER], 'scope': cases, 'command_templates': command_templates(),
           'order': [arm_key(*row) for row in ORDER], 'fixed_denominator': 2, 'frozen_evidence_files': evidence_count,
           'sandbox': str(BOX), 'engine': str(ENGINE), 'engine_version': plan['engine']['version'],
           'engine_sha256': plan['engine']['sha256'], 'campaign_index_sha256': source_sha['data/levels/index.json'],
           'driver_files': {name: {'source': str(NATIVE / name), 'sha256': launcher[NATIVE / name],
                                   'resource': f'tools/verification/{name}'} for name in DRIVERS},
           'common': plan['common'], 'replay': plan['replay']}
    check_source(pre, stock, protected=True)
    return pre


def clean_cache(stock, pre):
    stock['empty_godot_window']()
    check_source(pre, stock)
    need(sha(ENGINE) == pre['engine_sha256'], 'Pinned engine changed')
    selected = [paths(row['level']) for row in pre['scope'].values()]
    resources = overlays().values()
    leaves = [path for inputs in selected for path in inputs] + [path for file in resources for path in (file, file.with_suffix('.gd.uid'))]
    need(all(map(vacant, leaves)), 'Private fixture, campaign shadow or owned resource overlay is present')
    need(all(path.parent.is_dir() and not path.parent.is_symlink() for path in leaves), 'Private resource directory is unavailable')
    return stock['verify_cache']({'sandbox': str(BOX), 'cases': list(pre['scope'].values())}, pre['campaign_index_sha256'])


def verify_installed(pre, case, label):
    target, shadow = paths(case['level'])
    expected = case['fixture']['sha256']
    need(regular(target) and sha(target) == expected and vacant(shadow) and sha(ENGINE) == pre['engine_sha256'],
         'Private fixture, engine or campaign shadow differs')
    for name, expected in pre['source_sha256'].items():
        need(regular(BOX / name) and sha(BOX / name) == expected, f'Private source differs: {name}')
    for name, path in overlays().items():
        if label == 'search':
            need(regular(path) and sha(path) == pre['driver_files'][name]['sha256'], f'Installed driver differs: {name}')
        else:
            need(vacant(path) and vacant(path.with_suffix('.gd.uid')), f'Search overlay remains during replay: {name}')


def native(arm, policy, case, stage_dir, label, pre, base, stock, staged, holder, *, proof=None, proof_sha=None):
    stage_dir.mkdir()
    log, report = stage_dir / f'{label}.log', stage_dir / 'report.json'
    command = pre['command_templates'][label]
    options = command['environment']
    expected = case['fixture']['sha256']
    replacements = {'<engine>': str(ENGINE), '<sandbox>': str(BOX), '<level>': str(case['level']),
                    '<fixture-sha256>': expected, '<report>': str(report), '<prefix-policy>': policy, '<proof>': str(proof)}
    argv = [replacements.get(value, value) for value in command['argv']]
    row = {'arm': arm, 'stage': label, 'prefix_policy': policy, 'status': 'incomplete', 'exit': None,
           'argv': argv, 'environment': options, 'timeout_s': command['timeout_s'], 'fixture_sha256': expected,
           'cleared_environment': [*base['ENV_PREFIXES'], *base['ENV_NAMES']],
           'quiet_before_native': False, 'quiet_after_native': False}
    holder[label] = row
    temp = None
    try:
        stock['empty_godot_window']()
        row['quiet_before_native'] = True
        check_source(pre, stock)
        verify_installed(pre, case, label)
        row['fixture_sha256_before'] = expected
        if label == 'search':
            need(vacant(report), 'Fresh native report path became occupied')
            row['driver_sha256_before'] = {name: sha(path) for name, path in overlays().items()}
        env = {key: value for key, value in os.environ.items()
               if key not in base['ENV_NAMES'] and not key.startswith(base['ENV_PREFIXES'])}
        with tempfile.TemporaryDirectory(prefix=f'.{label}-userdata-', dir=stage_dir) as isolated:
            temp = Path(isolated)
            userdata = {f'XDG_{key}_HOME': str(temp / key.lower()) for key in ('DATA', 'CONFIG', 'CACHE')}
            row['user_data_environment'] = userdata
            for path in userdata.values():
                Path(path).mkdir()
            if label == 'replay':
                need(regular(proof), 'Expected a regular exact provisional proof')
                row['proof_sha256_before'] = sha(proof)
                need(row['proof_sha256_before'] == proof_sha, 'Exact provisional proof changed before replay')
            row['exit'], row['wall_s'], _ = staged['run_native'](argv, log, env | userdata | options, row['timeout_s'])
        stock['empty_godot_window']()
        row['quiet_after_native'] = True
        check_source(pre, stock)
        verify_installed(pre, case, label)
        row['fixture_sha256_after'] = expected
        if label == 'search':
            row['driver_sha256_after'] = {name: sha(path) for name, path in overlays().items()}
        else:
            row['proof_sha256_after'] = sha(proof)
            need(row['proof_sha256_after'] == proof_sha, 'Exact provisional proof changed during replay')
        need(row['exit'] in (0, 1, 2), f'{label} did not terminate with a native exit: {row["exit"]}')
        row['status'] = 'completed'
    except ERRORS as error:
        row['error'] = str(error) or 'Interrupted'
        raise
    finally:
        row['log_sha256'] = sha(log) if regular(log) else None
        if label == 'search':
            row['report_sha256'] = sha(report) if regular(report) else None
        row['user_data_removed'] = temp is None or vacant(temp)
        stock['json_write'](stage_dir / f'{label}.native.json', row)
    return row


def stock_parser():
    return runpy.run_path(str(STAGED))


def search_with_overlay(arm, policy, case, directory, pre, base, stock, staged, holder):
    owned = overlays()
    archive = directory / 'overlays'
    archive.mkdir()
    sidecars = [path.with_suffix('.gd.uid') for path in owned.values()]
    need(all(map(vacant, (*owned.values(), *sidecars))), 'Search overlay paths are occupied')
    created = {}
    try:
        with ExitStack() as stack:
            for name, path in owned.items():
                slot = archive / name
                slot.mkdir()
                artifact = pre['driver_files'][name]
                stack.enter_context(stock['install_fixture'](slot, Path(artifact['source']), path, artifact['sha256']))
            return native(arm, policy, case, directory / 'search', 'search', pre, base, stock, staged, holder)
    finally:
        for path in sidecars:
            if not vacant(path):
                need(regular(path), f'Unexpected owned search sidecar: {path.name}')
                created[path.name] = sha(path)
                path.unlink()
        stock['json_write'](archive / 'cleanup.json', {'owned_resources_absent': all(map(vacant, owned.values())),
                                                     'owned_uid_files_removed': created})


def read_search(directory, receipt, pre, case, policy, host, base):
    output = (directory / 'search.log').read_bytes()
    need(digest(output) == receipt['log_sha256'], 'Native search log changed before verification')
    raw = (directory / 'report.json').read_bytes()
    need(digest(raw) == receipt['report_sha256'], 'Native search report changed before verification')
    _, lines = host['validate_native'](output.decode(errors='replace'), pre['engine_version'])
    report = base['decode'](raw)
    status = report['status']
    need({'provisional_win': 0, 'exhausted': 1, 'incomplete': 2}.get(status) == receipt['exit']
         and [line for line in lines if line.startswith('PREFIX_SEARCH ')] == [f'PREFIX_SEARCH {status}'],
         'Native search exit, marker or report differs')
    need(status != 'incomplete', f"Native search incomplete: {report.get('error', '')}")
    c = case['controls']
    expected = {'level': case['level'], 'fixture_sha256': case['fixture']['sha256'], 'prefix_policy': policy,
                'goal_type': c['goal_type'], 'required': c['required'], 'counting_supply': c['counting_supply'],
                'three_star_max_shots': c['three_star_cap'], 'target_depth': 5, 'target_window': [4, 6],
                'opening_share_limit': .65, 'max_consecutive_stalls': 1, 'beam': 3, 'offsets': 1,
                'batch_size': 40, 'mode': 'full', 'hud': False}
    need(all(type(report.get(key)) is type(value) and report[key] == value for key, value in expected.items()),
         'Native case, policy or frozen controls differ')
    host['check_depths'](report, 6)
    if policy == 'off':
        need(all(not row[kind][reason] for row in report['depth_rows'] for reason in POLICY
                 for kind in ('predicted_rejections', 'exact_rejections')), 'OFF recorded a disabled rejection')
    shots, counts = report['shots'], report['prefix_counts']
    host['check_counts'](counts, c['counting_supply'])
    if status == 'exhausted':
        need(shots == [] and counts == [], 'Exhausted search emitted a provisional proof')
    else:
        host['verify_aims'](shots, 6)
        need(len(shots) == len(counts) == len(report['depth_rows']) and counts[-1] >= c['required'],
             'Provisional route lacks a complete winning sequence')
        if policy == 'on':
            need(host['route_checks']({'removed': counts, 'won': True}, c['required'], [4, 6], len(shots))['qualified'],
                 'ON provisional route contradicts its checks')
    return report


def read_replay(directory, receipt, pre, case, shots, counts, host, staged):
    data = (directory / 'replay.log').read_bytes()
    need(digest(data) == receipt['log_sha256'] and receipt['exit'] == 0, 'Stock replay failed or log changed')
    output = data.decode(errors='replace')
    host['validate_native'](output, pre['engine_version'])
    required = case['controls']['required']
    outcome, record = staged['read_replay'](output, len(shots), required)
    need(set(record) in ({'removed', 'won'}, {'removed', 'won', 'unfired_prefix'}), 'Stock replay has unknown fields')
    actual = record['removed']
    host['check_counts'](actual, case['controls']['counting_supply'])
    criteria = host['route_checks'](record, required, [4, 6], len(shots))
    if outcome == 'verified_win' and not criteria['qualified']:
        outcome = 'nonqualifying_win'
    return {'native': record, 'outcome': outcome, 'criteria': criteria, 'qualified': criteria['qualified'],
            'proof_sha256': receipt['proof_sha256_after'], 'completed_prefixes': len(actual),
            'unfired_prefix_reported': 'unfired_prefix' in record, 'provisional_prefix_counts': counts,
            'prefix_counts_match_provisional': actual == counts,
            'differing_shared_prefixes': [i for i, (a, b) in enumerate(zip(counts, actual), 1) if a != b]}


def perform_arm(arm, policy, case, directory, fixture, pre, row, mirror_count, stock, base, host, staged):
    row.update(status='incomplete', native={}, cleanup={'status': 'incomplete'})
    directory.mkdir()
    write = stock['json_write']
    local_status = 'incomplete'
    prerequisites = False
    try:
        need(clean_cache(stock, pre) == mirror_count, 'Private pre-arm cache differs')
        fixture_sha, level = case['fixture']['sha256'], case['level']
        need(regular(fixture) and sha(fixture) == fixture_sha, 'Sealed exact fixture changed')
        prerequisites = True
        with stock['install_fixture'](directory, fixture, paths(level)[0], fixture_sha):
            receipt = search_with_overlay(arm, policy, case, directory, pre, base, stock, staged, row['native'])
            report = read_search(directory / 'search', receipt, pre, case, policy, host, base)
            counts, shots = report['prefix_counts'], report['shots']
            keys = ('status', 'prefix_counts', 'candidate_simulations', 'exact_replays', 'root_replays', 'search_simulations')
            search = row['search'] = {key: report[key] for key in keys} | {'report_sha256': receipt['report_sha256']}
            if report['status'] == 'exhausted':
                local_status = 'exhausted'
            else:
                proof = directory / 'search' / f'solution_{level}.json'
                need(vacant(proof), 'Exact provisional proof path became occupied')
                envelope = {'schema': 1, 'seed': case['seed'], 'level': level, 'fixture_sha256': fixture_sha,
                            'required': report['required'], 'three_star_max_shots': report['three_star_max_shots'],
                            'source_report_sha256': search['report_sha256'], 'shots': shots}
                write(proof, envelope)
                raw = proof.read_bytes()
                need(base['decode'](raw) == envelope, 'Exact provisional proof changed while writing')
                proof_sha = search['proof_sha256'] = digest(raw)
                replay = native(arm, policy, case, directory / 'replay', 'replay', pre, base, stock, staged, row['native'],
                                proof=proof, proof_sha=proof_sha)
                need(sha(directory / 'search/report.json') == search['report_sha256'], 'Search report changed during replay')
                row['replay'] = read_replay(directory / 'replay', replay, pre, case, shots, counts, host, staged)
                local_status = 'qualified' if row['replay']['qualified'] else 'nonqualifying'
    except ERRORS as error:
        row['error'] = str(error) or 'Interrupted'
        if not prerequisites or isinstance(error, KeyboardInterrupt):
            raise
    finally:
        try:
            count = clean_cache(stock, pre)
            need(count == mirror_count and not list(directory.rglob('.*-userdata-*')), 'Private post-arm cache or XDG differed')
            row['cleanup'] = {'status': 'complete', 'fixture_absent': True, 'shadow_absent': True,
                              'overlays_absent': True, 'user_data_removed': True, 'quiet': True,
                              'private_files_verified': count}
        except ERRORS as error:
            row['cleanup']['error'] = str(error) or 'Interrupted'
            if isinstance(error, KeyboardInterrupt):
                raise
        finally:
            write(directory / 'cleanup.json', row['cleanup'])
    if row['cleanup']['status'] == 'complete':
        row['status'] = local_status


def pair_outcome(arms, key):
    off, on = (arms[f'{key}-{policy}']['status'] for policy in ('off', 'on'))
    if {off, on} - COMPLETE:
        return 'incomplete'
    return {(False, False): 'neither', (False, True): 'only_on', (True, False): 'only_off', (True, True): 'both'}[
        off == 'qualified', on == 'qualified']


def run(pre, stock, base, host, staged):
    out = HERE / 'run-1'
    out.mkdir()
    write = stock['json_write']
    terminal = {'status': 'incomplete', 'exit': 2, 'fixed_denominator': 2, 'order': pre['order'], 'preflight': pre,
                'arms': {arm: {'status': 'blocked'} for arm in pre['order']}}
    arms = terminal['arms']
    try:
        write(out / 'preflight.json', pre)
        verified = clean_cache(stock, pre)
        terminal['private_files_verified'] = verified
        archive = out / 'fixtures'
        archive.mkdir()
        for key, case in pre['scope'].items():
            ref = case['fixture']
            raw = stock['git']('show', f"{ref['revision']}:{ref['path']}")
            need(digest(raw) == ref['sha256'], f'Sealed fixture differs: {key}')
            (archive / f'{key}.json').write_bytes(raw)
        for seed, level, policy in ORDER:
            key, arm = case_key(seed, level), arm_key(seed, level, policy)
            row = arms[arm] = {'status': 'incomplete'}
            perform_arm(arm, policy, pre['scope'][key], out / arm, archive / f'{key}.json', pre, row, verified,
                        stock, base, host, staged)
            need(row['cleanup']['status'] == 'complete', f'{arm} restoration failed')
    except ERRORS as error:
        terminal['error'] = str(error) or 'Interrupted'
    finally:
        for row in arms.values():
            if row['status'] == 'blocked':
                row['reason'] = terminal.get('error', 'A preceding prerequisite or restoration failed')
        terminal['pairs'] = {key: pair_outcome(arms, key) for key in pre['scope']}
        if 'error' not in terminal and 'incomplete' not in terminal['pairs'].values():
            terminal.update(status='complete', exit=0)
        terminal['artifact_sha256'] = {p.relative_to(out).as_posix(): sha(p) for p in sorted(out.rglob('*')) if regular(p)}
        write(out / 'terminal.json', terminal)
    return terminal['exit']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('preflight', 'run'))
    parser.add_argument('--revision', required=True)
    parser.add_argument('--manifest-sha256', required=True)
    args = parser.parse_args()
    try:
        need(sha(STOCK) == STOCK_SHA and sha(BASE) == BASE_SHA, 'Pinned reusable helper changed')
        stock, base = runpy.run_path(str(STOCK)), runpy.run_path(str(BASE))
        if args.action == 'preflight':
            print(json.dumps(preflight(args.revision, args.manifest_sha256, base, stock), sort_keys=True), flush=True)
            return 0
        with base['lead_lock']():
            pre = preflight(args.revision, args.manifest_sha256, base, stock)
            need(sha(HOST) == pre['source_sha256'][str(HOST.relative_to(REPO))], 'Reviewed host parser differs')
            # The stock parsers are already content-pinned by preflight.
            sys.path.insert(0, str(HOST.parent))
            host, staged = runpy.run_path(str(HOST)), stock_parser()
            signal.signal(signal.SIGTERM, stock['interrupted'])
            return run(pre, stock, base, host, staged)
    except ERRORS as error:
        parser.exit(2, f'Ablation launcher: {error or "interrupted"}\n')


if __name__ == '__main__':
    raise SystemExit(main())
