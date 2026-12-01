"""Run one frozen provisional 121/9107 beam search and at most one stock replay."""

import argparse
from contextlib import ExitStack
import hashlib
import json
from math import isfinite
import os
from pathlib import Path
import re
import runpy
import shutil
import signal
import struct
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
WORK = HERE.parent
REPO = WORK / 'Snack-smash'
FROZEN = WORK / '98-prefix-plan'
DRIVER_DIR = WORK / '98-prefix-search'
CHECKER = WORK / '98-prefix-audit/check_run.py'
STOCK = WORK / 'late-settle-preflight/run-stock.py'
BASE = WORK / '9102-opener-full-run/run-full.py'
ENGINE = WORK / 'toolchain/bin/Godot_v4.6-stable_linux.x86_64'
BOX = Path('/tmp/ssbox/lead')
LEVEL, SEED, REVISION = 9107, 121, 'c9b6a33ae7e914bc146d5567c4a278d21b0441a1'
NAMES = ('prefix_search.gd', 'run_prefix_search.gd')
PROFILE = 'tools/gameplay/gen/replay_progress.gd'
ENGINE_SHA = '9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898'
FIXTURE_SHA = 'e478262f9331926a8f26b66ebb1fa97e120bcb19b3063280ca87b79cf7468e62'
HISTORICAL = 'fb4063b16d571966dc9ba88a9320e677f2e24bd8'
RUNTIME = ('assets', 'data', 'i18n', 'project.godot', 'scenes', 'scripts', 'shaders', 'tests/gameplay/support', PROFILE)
SEARCH_EXIT = {'provisional_win': 0, 'exhausted': 1, 'incomplete': 2}
REJECTIONS = {'unfired', 'loss', 'decreasing', 'opening', 'stall', 'early_win', 'non_three_star', 'invalid_native'}
ERRORS = (OSError, ValueError, TypeError, KeyError, OverflowError, struct.error, subprocess.SubprocessError, KeyboardInterrupt)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def vacant(path):
    return not path.exists() and not path.is_symlink()


def paths():
    name = f'level_{LEVEL}.json'
    overlays = {name: BOX / 'tools/verification' / name for name in NAMES}
    target, shadow = BOX / 'tests/gameplay/levels' / name, BOX / 'data/levels' / name
    return target, shadow, overlays


def captured_outcome(counts, controls):
    if not counts:
        return {'depth': 0, 'opening_pass': False, 'within_window': False, 'progress_pass': False, 'qualified': False}
    window = controls['window']
    opening = counts[0] * 100 <= 65 * controls['required']
    in_window = window[0] <= len(counts) <= window[1]
    progress = all(a != b or b != c for a, b, c in zip([0, *counts], counts, counts[1:]))
    return {'depth': len(counts), 'opening_pass': opening, 'within_window': in_window,
            'progress_pass': progress, 'qualified': opening and in_window and progress}


def exact_shots(shots, limit):
    need(type(shots) is list and 1 <= len(shots) <= limit, 'Provisional proof has invalid aim count')
    for vector in shots:
        need(type(vector) is list and len(vector) == 3 and all(type(value) in (int, float) and isfinite(value) for value in vector),
             'Provisional proof has invalid or nonfinite coordinate')
        need(list(struct.unpack('>fff', struct.pack('>fff', *vector))) == vector, 'Provisional aim coordinates are not exact float32')


def counts_ok(counts, controls):
    return type(counts) is list and all(type(count) is int and 0 <= count <= controls['counting_supply'] for count in counts) \
        and counts == sorted(counts)


def preflight(revision, manifest_sha, base, stock):
    manifest = HERE / 'launcher.sha256'
    need(sha(manifest) == manifest_sha, 'Launcher manifest differs')
    launcher = base['pins'](manifest, HERE, sha)
    freeze = FROZEN / 'freeze.sha256'
    scripts = {name: DRIVER_DIR / name for name in NAMES}
    need(launcher.keys() == {Path(__file__).resolve(), freeze, CHECKER, STOCK, BASE, *scripts.values()},
         'Launcher manifest inventory differs')
    pins = base['pins'](freeze, FROZEN, sha)
    plan_path = FROZEN / 'plan.json'
    plan = read(plan_path)
    commands_path = FROZEN / 'commands.json'
    commands = read(commands_path)
    need(plan['source_revision'] == revision == REVISION and plan['seed'] == SEED and plan['level'] == LEVEL
         and plan['fixed_fps'] == 60 and plan['maximum_attempts'] == 1, 'Frozen fixture or revision differs')
    controls, search, replay = (plan[key] for key in ('controls', 'search', 'replay'))
    need(controls == {'required': 8, 'counting_supply': 9, 'objects': 37, 'base_shots': 14, 'three_star_cap': 7,
                      'target_depth': 6, 'window': [5, 7], 'opening_share_limit': 0.65, 'max_consecutive_stalls': 1,
                      'target_ids': ['p11', 'p13', 'p14', 'p15', 'p33', 'p34', 'p35', 'p36', 'p37']},
         'Frozen qualification controls differ')
    need(search == {'mode': 'full', 'hud': False, 'beam': 3, 'offsets': 1, 'batch_size': 40, 'cap_candidates': 150,
                    'exact_per_depth_cap': 5, 'extra_shots': 0, 'jitter': 0, 'seed': 1, 'timeout_s': 900, 'energy_multiplier': 1.0}
         and replay == {'script': PROFILE, 'mode': 'full', 'timeout_s': 600, 'gate': 'provisional_only',
                        'prefix_divergence': 'report_even_if_independently_qualified',
                        'proof_transfer': 'same_exact_float32_order'},
         'Frozen search or replay budget differs')
    target, shadow, installed = paths()
    need(commands['clear_env_names'] == list(base['ENV_NAMES'])
         and commands['clear_env_prefixes'] == list(base['ENV_PREFIXES'])
         and commands['sandbox_level_path'] == target.relative_to(BOX).as_posix()
         and commands['forbidden_shadow'] == shadow.relative_to(BOX).as_posix()
         and commands['overlay_paths'] == [path.relative_to(BOX).as_posix() for path in installed.values()]
         and commands['search']['exit_status'] == SEARCH_EXIT, 'Frozen command scope differs')
    evidence = base['pins'](FROZEN / 'evidence.sha256', FROZEN, sha)
    source = base['pins'](FROZEN / 'source.sha256', REPO, sha)
    fixture = (FROZEN / plan['fixture']['path']).resolve()
    need(fixture == FROZEN / f'level_{LEVEL}.json' and sha(fixture) == pins[fixture] == plan['fixture']['sha256'] == FIXTURE_SHA,
         'Frozen raw fixture differs')
    board = read(fixture)
    goal, products = board['goal'], board['products']
    counted = [item['id'] for item in products if item.get('counts_for_goal', True)
               and not item.get('protected', False) and item['product_id'] in goal['product_ids']]
    need(board['id'] == LEVEL and board['world'] == 'alpine' and goal['type'] == 'remove_tagged'
         and len(products) == controls['objects'] and len(counted) == controls['counting_supply']
         and counted == controls['target_ids']
         and board['base_shots'] == controls['base_shots'] and goal['required'] == controls['required']
         and board['stars']['three_star_max_shots'] == controls['three_star_cap'], 'Ordinary loaded fixture controls differ')
    git = stock['git']
    need(git('rev-parse', 'HEAD').decode().strip() == git('rev-parse', 'origin/main').decode().strip() == revision
         and not git('status', '--porcelain'), 'Use the exact clean main checkout')
    need(not git('diff', '--name-only', HISTORICAL, revision, '--', *RUNTIME),
         'Stock native source differs from the archived 121 comparator')
    for path, digest in source.items():
        rel = path.relative_to(REPO).as_posix()
        need(hashlib.sha256(git('show', revision + ':' + rel)).hexdigest() == digest,
             f'Pinned stock source differs from exact Git revision: {rel}')
    activated = shutil.which('godot')
    need(Path(plan['engine']['path']) == ENGINE and activated is not None and Path(activated).resolve() == ENGINE
         and sha(ENGINE) == plan['engine']['sha256'] == ENGINE_SHA
         and os.access(ENGINE, os.X_OK), 'Activate the pinned Godot toolchain')
    need(vacant(HERE / 'run-1'), 'Frozen prototype has already been attempted')
    return {'revision': revision, 'launcher_manifest_sha256': manifest_sha, 'freeze_sha256': launcher[freeze],
            'plan_sha256': pins[plan_path], 'commands_sha256': pins[commands_path], 'command_templates': commands,
            'checker_sha256': launcher[CHECKER], 'scope': {'seed': SEED, 'level': LEVEL},
            'fixture_source': str(fixture), 'fixture_sha256': FIXTURE_SHA, 'sandbox': str(BOX),
            'engine': str(ENGINE), 'engine_version': plan['engine']['version'], 'engine_sha256': ENGINE_SHA,
            'campaign_index_sha256': source[REPO / 'data/levels/index.json'],
            'stock_replay_sha256': source[REPO / PROFILE],
            'driver_files': {name: {'source': str(path), 'sha256': launcher[path], 'resource': f'tools/verification/{name}'}
                             for name, path in scripts.items()},
            'frozen_evidence_files': len(evidence), 'controls': controls, 'search': search, 'replay': replay,
            'fixed_fps': plan['fixed_fps'], 'historical': plan['historical']}


def clean_cache(stock, pre):
    stock['empty_godot_window']()
    target, shadow, overlays = paths()
    need(all(map(vacant, (target, shadow, *overlays.values(), *(path.with_suffix('.gd.uid') for path in overlays.values())))),
         'Private fixture, campaign shadow or owned resource overlay is present')
    need(all(path.parent.is_dir() and not path.parent.is_symlink() for path in (target, *overlays.values())),
         'Private fixture or resource directory is unavailable')
    return stock['verify_cache']({'sandbox': str(BOX), 'cases': [{'level': LEVEL}]}, pre['campaign_index_sha256'])


def verify_overlay(pre, label):
    target, shadow, overlays = paths()
    need(not target.is_symlink() and sha(target) == pre['fixture_sha256'] and vacant(shadow)
         and sha(ENGINE) == pre['engine_sha256'] and sha(BOX / PROFILE) == pre['stock_replay_sha256'],
         'Private fixture, engine, replay script or campaign shadow differs')
    for name, path in overlays.items():
        if label == 'search':
            need(path.is_file() and not path.is_symlink() and sha(path) == pre['driver_files'][name]['sha256'],
                 f'Installed observer differs: {name}')
        else:
            need(vacant(path) and vacant(path.with_suffix('.gd.uid')), f'Search overlay remains during stock replay: {name}')


def native(stage_dir, label, pre, base, stock, holder, proof=None):
    target, _, overlays = paths()
    log = stage_dir / f'{label}.log'
    report_path = stage_dir / 'report.json'
    command = pre['command_templates'][label]
    overrides = command['environment']
    substitutions = {'<pinned-godot>': str(ENGINE), '<private-project>': str(BOX),
                     '<absolute-fresh-search-report>': str(report_path), '<exact-proof>': str(proof)}
    argv = [substitutions.get(argument, argument) for argument in command['argv']]
    need(command['timeout_s'] == pre[label]['timeout_s'], 'Frozen command timeout mismatch')
    row = {'stage': label, 'status': 'incomplete', 'exit': None, 'argv': argv, 'environment': overrides,
           'timeout_s': pre[label]['timeout_s'], 'fixture_sha256': pre['fixture_sha256'],
           'cleared_environment': [*base['ENV_PREFIXES'], *base['ENV_NAMES']],
           'quiet_before_native': False, 'quiet_after_native': False}
    holder[label] = row
    temp = None
    try:
        stock['empty_godot_window']()
        row['quiet_before_native'] = True
        verify_overlay(pre, label)
        row['fixture_sha256_before'] = sha(target)
        if label == 'search':
            need(vacant(report_path), 'Search report output is already occupied')
            row['driver_sha256_before'] = {name: sha(path) for name, path in overlays.items()}
        else:
            row['proof_sha256_before'] = sha(proof)
        env = {key: value for key, value in os.environ.items()
               if key not in base['ENV_NAMES'] and not key.startswith(base['ENV_PREFIXES'])}
        with tempfile.TemporaryDirectory(prefix=f'.{label}-userdata-', dir=stage_dir) as isolated:
            temp = Path(isolated)
            userdata = {f'XDG_{key}_HOME': str(temp / key.lower()) for key in ('DATA', 'CONFIG', 'CACHE')}
            row['user_data_environment'] = userdata
            for path in userdata.values():
                Path(path).mkdir()
            with log.open('x') as stream:
                try:
                    result = subprocess.run(argv, env=env | userdata | overrides, timeout=row['timeout_s'],
                                            stdout=stream, stderr=subprocess.STDOUT)
                    row['exit'] = result.returncode
                except subprocess.TimeoutExpired:
                    row['exit'] = 'timeout'
        stock['empty_godot_window']()
        row['quiet_after_native'] = True
        verify_overlay(pre, label)
        row['fixture_sha256_after'] = sha(target)
        if label == 'search':
            row['driver_sha256_after'] = {name: sha(path) for name, path in overlays.items()}
        else:
            row['proof_sha256_after'] = sha(proof)
            need(row['proof_sha256_before'] == row['proof_sha256_after'], 'Provisional proof changed during stock replay')
        need(row['exit'] in (0, 1, 2), f'{label} did not terminate with a native exit: {row["exit"]}')
        row['status'] = 'completed'
    except ERRORS as error:
        row['error'] = str(error) or 'Interrupted'
        raise
    finally:
        row['log_sha256'] = sha(log) if log.is_file() else None
        row['user_data_removed'] = temp is None or vacant(temp)
        if label == 'search':
            row['report_sha256'] = sha(report_path) if report_path.is_file() else None
        stock['json_write'](stage_dir / f'{label}.native.json', row)
    return row


def check_log(log, pre, shutdown):
    lines = log.read_text().splitlines()
    banners = [line for line in lines if line.startswith('Godot Engine ')]
    need(len(banners) == 1 and banners[0].startswith(f"Godot Engine v{pre['engine_version']} - "),
         'Native engine banner differs')
    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith(('ERROR:', 'SCRIPT ERROR:', 'Parse Error', 'Replay failed', 'Replay stalled', 'FATAL')):
            need(shutdown.fullmatch(stripped), f'Unexpected native error: {line}')
    return lines


def check_search(out, pre, receipt, shutdown):
    log, report_path = out / 'search.log', out / 'report.json'
    lines = check_log(log, pre, shutdown)
    report = read(report_path)
    controls, search = pre['controls'], pre['search']
    base_fields = {'fixture_sha256': pre['fixture_sha256'], 'seed': SEED, 'level': LEVEL,
                   'required': controls['required'], 'three_star_max_shots': controls['three_star_cap'],
                   'target_depth': controls['target_depth'], 'target_window': controls['window'],
                   'opening_share_limit': controls['opening_share_limit'], 'max_consecutive_stalls': controls['max_consecutive_stalls'],
                   'beam': search['beam'], 'offsets': search['offsets'], 'batch_size': search['batch_size'],
                   'mode': search['mode'], 'hud': search['hud']}
    status = report['status']
    need(status in SEARCH_EXIT and SEARCH_EXIT[status] == receipt['exit']
         and [line for line in lines if line.startswith('PREFIX_SEARCH ')] == [f'PREFIX_SEARCH {status}']
         and receipt['report_sha256'] == sha(report_path), 'Native search exit, marker or report differs')
    need(all(report.get(key) == value for key, value in base_fields.items()), 'Provisional search controls differ')
    need(status != 'incomplete', f"Native search incomplete: {report.get('error', '')}")
    counters = ('candidate_simulations', 'exact_replays', 'root_replays', 'search_simulations')
    need(all(type(report.get(key)) is int and report[key] >= 0 for key in counters)
         and report['search_simulations'] == sum(report[key] for key in counters[:-1]) and report['root_replays'] == 1,
         'Native search simulation accounting differs')
    depth = report['depth_rows']
    need(type(depth) is list and 1 <= len(depth) <= controls['three_star_cap'], 'Native search depth rows are missing or exceed cap')
    parents = 1
    for ordinal, row in enumerate(depth, 1):
        metrics = ('depth', 'parents', 'candidate_simulations', 'predicted_eligible', 'exact_replays',
                   'exact_eligible', 'retained')
        need(all(type(row.get(key)) is int and row[key] >= 0 for key in metrics)
             and row['depth'] == ordinal and row['parents'] == parents and 1 <= parents <= search['beam'],
             'Native search depth/prefix accounting differs')
        for key in ('predicted_rejections', 'exact_rejections'):
            rejected = row[key]
            need(set(rejected) == REJECTIONS and all(type(value) is int and value >= 0 for value in rejected.values())
                 and rejected['invalid_native'] == 0, 'Native rejection counters differ')
        need(row['candidate_simulations'] <= parents * search['cap_candidates']
             and row['candidate_simulations'] == row['predicted_eligible'] + sum(row['predicted_rejections'].values())
             and row['exact_replays'] <= min(search['exact_per_depth_cap'], row['predicted_eligible'])
             and row['exact_replays'] == row['exact_eligible'] + sum(row['exact_rejections'].values())
             and row['retained'] <= search['beam']
             and row['exact_eligible'] == row['retained'] + int(status == 'provisional_win' and ordinal == len(depth)),
             'Native search exceeded or contradicted its frozen bounds')
        parents = row['retained']
    need(all(report[key] == sum(row[key] for row in depth) for key in ('candidate_simulations', 'exact_replays')),
         'Native search totals differ from depth-row charges')
    counts, shots = report['prefix_counts'], report['shots']
    need(counts_ok(counts, controls), 'Native provisional prefix counts are malformed')
    if status == 'exhausted':
        need(counts == [] and shots == [] and (not parents or len(depth) == controls['three_star_cap']),
             'Exhausted search emitted a provisional aim sequence or stopped too early')
    else:
        exact_shots(shots, controls['three_star_cap'])
        need(len(counts) == len(shots) == len(depth) and counts[-1] >= controls['required'] > max(counts[:-1], default=0)
             and captured_outcome(counts, controls)['qualified'], 'Provisional route contradicts its frozen criteria')
    return report


def check_replay(out, pre, receipt, proof, provisional, shutdown):
    log = out / 'replay.log'
    lines = check_log(log, pre, shutdown)
    native = [line.removeprefix('REPLAY ') for line in lines if line.startswith('REPLAY ')]
    need(receipt['exit'] == 0 and len(native) == 1, 'Expected one clean strictly recorded stock replay')
    result = json.loads(native[0])
    counts, controls = result['removed'], pre['controls']
    aims = len(provisional['shots'])
    need(set(result) in ({'removed', 'won'}, {'removed', 'won', 'unfired_prefix'})
         and type(result['won']) is bool and counts_ok(counts, controls), 'Stock replay shape differs')
    if 'unfired_prefix' in result:
        prefix = result['unfired_prefix']
        need(not result['won'] and type(prefix) is int and prefix == len(counts) + 1 and prefix <= aims,
             'Stock early-terminal prefix is contradictory')
    else:
        need(len(counts) == aims and (not result['won'] or counts[-1] >= controls['required'] > max(counts[:-1], default=0)),
             'Stock strict route is incomplete or goal crossing is contradictory')
    criteria = captured_outcome(counts, controls)
    qualified = result['won'] and criteria['qualified'] and 'unfired_prefix' not in result
    return {'native': result, 'qualified': qualified, 'criteria': criteria, 'proof_sha256': sha(proof),
            'prefix_counts_match_provisional': counts == provisional['prefix_counts'],
            'provisional_prefix_counts': provisional['prefix_counts'], 'completed_prefixes': len(counts),
            'unfired_prefix_reported': 'unfired_prefix' in result}


def install_search(out, pre, stock, holder, base):
    _, _, overlays = paths()
    directory = out / 'search'
    directory.mkdir()
    receipts = out / 'overlays'
    receipts.mkdir()
    uid_paths = [path.with_suffix('.gd.uid') for path in overlays.values()]
    need(all(map(vacant, (*overlays.values(), *uid_paths))), 'Search overlay or its UID already exists')
    created = {}
    try:
        with ExitStack() as stack:
            for name, target in overlays.items():
                slot = receipts / name
                slot.mkdir()
                artifact = pre['driver_files'][name]
                stack.enter_context(stock['install_fixture'](slot, Path(artifact['source']), target, artifact['sha256']))
            native(directory, 'search', pre, base, stock, holder)
    finally:
        for path in uid_paths:
            if not vacant(path):
                need(path.is_file() and not path.is_symlink(), f'Unexpected sidecar for owned resource: {path.name}')
                created[path.name] = sha(path)
                path.unlink()
        stock['json_write'](receipts / 'cleanup.json', {'owned_resources_absent': all(map(vacant, overlays.values())),
                                                       'owned_uid_files_removed': created})
    prove_search = check_search(directory, pre, holder['search'], stock['CLEANUP'])
    return prove_search


def run(pre, stock, base):
    out = HERE / 'run-1'
    out.mkdir()
    write = stock['json_write']
    terminal = {'status': 'incomplete', 'exit': 2, 'preflight': pre, 'native': {}, 'cleanup': {'status': 'incomplete'}}
    result_status, exit_code = 'incomplete', 2
    target, _, _ = paths()
    try:
        write(out / 'preflight.json', pre)
        mirror_count = clean_cache(stock, pre)
        fixture = out / 'fixture.input.json'
        shutil.copyfile(pre['fixture_source'], fixture)
        need(sha(fixture) == pre['fixture_sha256'], 'Frozen fixture copy differs')
        with stock['install_fixture'](out, fixture, target, pre['fixture_sha256']):
            report = install_search(out, pre, stock, terminal['native'], base)
            terminal['search'] = {'status': report['status'], 'prefix_counts': report['prefix_counts'],
                                  'candidate_simulations': report['candidate_simulations'], 'exact_replays': report['exact_replays'],
                                  'root_replays': report['root_replays'], 'search_simulations': report['search_simulations'],
                                  'report_sha256': terminal['native']['search']['report_sha256']}
            if report['status'] == 'exhausted':
                result_status, exit_code = 'search_exhausted', 1
            else:
                proof = out / 'search/solution_9107.json'
                need(vacant(proof), 'Stock proof output unexpectedly exists')
                write(proof, {'schema': 1, 'seed': SEED, 'level': LEVEL, 'fixture_sha256': pre['fixture_sha256'],
                              'required': pre['controls']['required'], 'three_star_max_shots': pre['controls']['three_star_cap'],
                              'source_report_sha256': terminal['search']['report_sha256'], 'shots': report['shots']})
                proof_sha = sha(proof)
                need(read(proof)['shots'] == report['shots'], 'Serialized exact aim order changed')
                terminal['search']['proof_sha256'] = proof_sha
                directory = out / 'replay'
                directory.mkdir()
                row = native(directory, 'replay', pre, base, stock, terminal['native'], proof=proof)
                need(row['proof_sha256_before'] == row['proof_sha256_after'] == proof_sha,
                     'Stock replay proof differs from frozen provisional proof')
                checked = terminal['replay'] = check_replay(directory, pre, row, proof, report, stock['CLEANUP'])
                if checked['qualified']:
                    result_status, exit_code = 'verified_qualified_route', 0
                else:
                    result_status, exit_code = 'provisional_replay_nonqualifying', 1
        count = clean_cache(stock, pre)
        need(count == mirror_count and not list(out.rglob('.*-userdata-*')), 'Private cache or XDG cleanup differs')
        terminal['cleanup'] = {'status': 'complete', 'fixture_absent': True, 'shadow_absent': True,
                               'user_data_removed': True, 'overlays_absent': True, 'quiet': True,
                               'private_files_verified': count}
        terminal['status'], terminal['exit'] = result_status, exit_code
    except ERRORS as error:
        terminal['error'] = str(error) or 'Interrupted'
    finally:
        if terminal['cleanup']['status'] != 'complete':
            try:
                count = clean_cache(stock, pre)
                need('mirror_count' in locals() and count == mirror_count and not list(out.rglob('.*-userdata-*')),
                     'Private cache or XDG cleanup differs')
                terminal['cleanup'] = {'status': 'complete', 'fixture_absent': True, 'shadow_absent': True,
                                       'user_data_removed': True, 'overlays_absent': True, 'quiet': True,
                                       'private_files_verified': count}
            except ERRORS as cleanup_error:
                terminal['cleanup']['error'] = str(cleanup_error) or 'Interrupted'
        terminal['artifact_sha256'] = {p.relative_to(out).as_posix(): sha(p) for p in sorted(out.rglob('*')) if p.is_file()}
        write(out / 'terminal.json', terminal)
    return terminal['exit']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('preflight', 'run'))
    parser.add_argument('--revision', required=True)
    parser.add_argument('--manifest-sha256', required=True)
    args = parser.parse_args()
    try:
        need(sha(STOCK) == '11c0ef8f447bcfabc8fd276f7c5882b6bbd311fe04a5910bf9673841d570267a'
             and sha(BASE) == 'a30427192b7ed6c0db883b18c521693ec44ccc782df854271eb3b5d2dcce5af8',
             'Pinned host helper differs')
        stock, base = runpy.run_path(str(STOCK)), runpy.run_path(str(BASE))
        if args.action == 'preflight':
            data = preflight(args.revision, args.manifest_sha256, base, stock)
            print(json.dumps(data, sort_keys=True), flush=True)
            return 0
        with base['lead_lock']():
            data = preflight(args.revision, args.manifest_sha256, base, stock)
            signal.signal(signal.SIGTERM, stock['interrupted'])
            return run(data, stock, base)
    except ERRORS as error:
        parser.exit(2, f'Prefix search launcher: {error or "interrupted"}\n')


if __name__ == '__main__':
    raise SystemExit(main())
