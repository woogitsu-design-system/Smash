"""Run one frozen serial stock–prefix pair on Alpine 120/9109."""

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
FROZEN = WORK / '100-transfer-plan'
NATIVE = WORK / '100-transfer-native'
CHECKER = WORK / '100-transfer-audit/check_run.py'
STOCK = WORK / 'late-settle-preflight/run-stock.py'
BASE = WORK / '9102-opener-full-run/run-full.py'
PREFIX = WORK / '98-prefix-runner/run-prefix.py'
STAGED = REPO / 'tools/verification/staged_full_solver.py'
ENGINE = WORK / 'toolchain/bin/Godot_v4.6-stable_linux.x86_64'
BOX = Path('/tmp/ssbox/lead')
LEVEL, SEED = 9109, 120
NAME = f'level_{LEVEL}.json'
ANCHOR = 'c9b6a33ae7e914bc146d5567c4a278d21b0441a1'
FIXTURE_SHA = 'a653763c4a638bb8e1fa112f190ed83b0314223d3f38087a46c92d1a69b3e95b'
ENGINE_SHA = '9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898'
NAMES = ('prefix_search.gd', 'run_prefix_search.gd', 'transfer_case.gd')
ARMS = ('stock','prefix')
STOCK_SEARCH = 'tests/gameplay/slow_solvability.gd'
PROFILE = 'tools/gameplay/gen/replay_progress.gd'
RUNTIME = ('assets','data','i18n','project.godot','scenes','scripts','shaders','tests/gameplay/support',
           STOCK_SEARCH, PROFILE, 'tools/verification/staged_full_solver.py')
TEST_PATHS = {'tests/gameplay/test_turntable.gd'}
STOCK_ENV = {'SOLVE_REAL':'1','SOLVE_BEAM':'3','SOLVE_OFFSETS':'1','SOLVE_EXTRA':'0','SOLVE_JITTER':'0','SOLVE_SEED':'1'}
ERRORS = (OSError,ValueError,TypeError,KeyError,OverflowError,struct.error,subprocess.SubprocessError,KeyboardInterrupt)
REJECTIONS = {'unfired','loss','decreasing','opening','stall','early_win','non_three_star','invalid_native'}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def vacant(path):
    return not path.exists() and not path.is_symlink()


def paths():
    return (BOX/'tests/gameplay/levels'/NAME, BOX/'data/levels'/NAME,
            {name:BOX/'tools/verification'/name for name in NAMES})


def preflight(revision, manifest_sha, base, stock):
    manifest, freeze = HERE/'launcher.sha256', FROZEN/'freeze.sha256'
    need(sha(manifest)==manifest_sha, 'Launcher manifest differs')
    launcher = base['pins'](manifest,HERE,sha)
    drivers = {name:NATIVE/name for name in NAMES}
    need(launcher.keys()=={Path(__file__).resolve(),freeze,CHECKER,STOCK,BASE,PREFIX,*drivers.values()},
         'Launcher manifest inventory differs')
    pins = base['pins'](freeze,FROZEN,sha)
    plan_path, commands_path, case_path = (FROZEN/name for name in ('plan.json','commands.json','case.json'))
    plan, commands, case = map(read,(plan_path,commands_path,case_path))
    controls, search, replay = (plan[key] for key in ('controls','search','replay'))
    need(plan['source_revision']==ANCHOR and plan['seed']==SEED and plan['level']==LEVEL
         and plan['fixed_fps']==60 and plan['arm_order']==list(ARMS) and plan['slot_denominator']==1
         and plan['eligible_slots']==[[SEED,LEVEL]] and plan['excluded_development_slots']==[[121,9107]]
         and plan['maximum_attempts_per_arm']==plan['maximum_independent_replays_per_arm']==1,
         'Frozen case, accounting or arm order differs')
    expected = {'required':10,'counting_supply':11,'objects':27,'base_shots':15,'three_star_cap':8,
                'target_depth':7,'window':[6,8],'opening_share_limit':.65,'max_consecutive_stalls':1}
    need(all(controls[key]==value for key,value in expected.items()) and all(case[key]==value for key,value in controls.items())
         and case['seed']==SEED and case['level']==LEVEL and case['fixture_sha256']==FIXTURE_SHA,
         'Frozen qualification controls differ')
    expected_search = {'mode':'full','hud':False,'beam':3,'offsets':1,'batch_size':40,'cap_candidates':150,
                       'exact_per_depth_cap':5,'extra_shots':0,'jitter':0,'seed':1,'timeout_s':900,'energy_multiplier':1.0}
    need(all(search[key]==value for key,value in expected_search.items()), 'Frozen search limits differ')
    need(commands['clear_env_names']==list(base['ENV_NAMES']) and commands['clear_env_prefixes']==list(base['ENV_PREFIXES']),
         'Frozen environment sanitation differs')
    for key,flags,deadline in (('stock_search',STOCK_ENV,900),('prefix_search',{},900),('replay',{'SOLVE_REAL':'1'},600)):
        need(commands[key]['environment']==flags and commands[key]['timeout_s']==deadline, f'Frozen {key} process bounds differ')
    need(replay['script']==PROFILE and replay['timeout_s']==600 and replay['mode']=='full'
         and replay['decrease_or_prior_crossing']=='valid_nonqualification','Frozen replay rules differ')
    evidence = base['pins'](FROZEN/'evidence.sha256',FROZEN,sha)
    source = base['pins'](FROZEN/'source.sha256',REPO,sha)
    fixture = Path(plan['fixture']['path']).resolve()
    need(fixture==FROZEN/NAME and sha(fixture)==pins[fixture]==plan['fixture']['sha256']==FIXTURE_SHA,
         'Frozen calibrated fixture differs')
    board = read(fixture)
    goal, products = board['goal'], board['products']
    counted = [row['id'] for row in products if row.get('counts_for_goal',True) and not row.get('protected',False)]
    need(board['id']==LEVEL and board['world']=='alpine' and goal['type']=='remove_percent'
         and goal['percent']==90 and (len(counted)*90+99)//100==goal['required']==10
         and len(products)==27 and len(counted)==11 and counted==controls['target_ids']
         and board['base_shots']==15 and board['stars']['three_star_max_shots']==8
         and not board.get('ball_sequence') and not board['platform'].get('turn_step_degrees')
         and not any(row.get('protected',False) for row in products), 'Frozen loaded fixture controls differ')
    git = stock['git']
    need(re.fullmatch(r'[0-9a-f]{40}',revision) and git('rev-parse','HEAD').decode().strip()==revision
         and not git('status','--porcelain'),'Use the exact clean checked-out revision')
    policy = plan['source_equivalence']
    need(set(policy['allowed_non_docs_changes'])==TEST_PATHS and tuple(policy['identical_paths'])==RUNTIME,
         'Frozen source equivalence rule differs')
    git('merge-base','--is-ancestor',ANCHOR,revision)
    changed = set(git('diff','--name-only',ANCHOR,revision,'--','.',':!docs').decode().splitlines())
    need(changed<=TEST_PATHS and not git('diff','--name-only',ANCHOR,revision,'--',*RUNTIME),
         'Launch revision changed native runtime')
    for path,digest in source.items():
        name = path.relative_to(REPO).as_posix()
        need(hashlib.sha256(git('show',revision+':'+name)).hexdigest()==digest,f'Pinned Git source differs: {name}')
    activated = shutil.which('godot')
    need(activated is not None and Path(activated).resolve()==ENGINE==Path(plan['engine']['path'])
         and sha(ENGINE)==plan['engine']['sha256']==ENGINE_SHA and os.access(ENGINE,os.X_OK),
         'Activate the pinned Godot toolchain')
    need(vacant(HERE/'run-1'),'The single frozen paired attempt already exists')
    return {'revision':revision,'runtime_anchor':ANCHOR,'allowed_non_docs_changes':sorted(changed),'arm_order':list(ARMS),
            'launcher_manifest_sha256':manifest_sha,'freeze_sha256':launcher[freeze],'plan_sha256':pins[plan_path],
            'case_sha256':pins[case_path],'commands_sha256':pins[commands_path],'command_templates':commands,
            'checker_sha256':launcher[CHECKER],'scope':{'seed':SEED,'level':LEVEL},'fixture_source':str(fixture),
            'fixture_sha256':FIXTURE_SHA,'sandbox':str(BOX),'engine':str(ENGINE),'engine_version':plan['engine']['version'],
            'engine_sha256':ENGINE_SHA,'campaign_index_sha256':source[REPO/'data/levels/index.json'],
            'stock_native_sha256':{name:source[REPO/name] for name in (STOCK_SEARCH,PROFILE)},
            'driver_files':{name:{'source':str(path),'sha256':launcher[path],'resource':f'tools/verification/{name}'}
                            for name,path in drivers.items()},'frozen_evidence_files':len(evidence),'controls':controls,
            'search':search,'replay':replay,'fixed_fps':plan['fixed_fps'],'historical':plan['prior_historical_context']}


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


def clean_cache(stock, pre):
    stock['empty_godot_window']()
    need(sha(ENGINE)==pre['engine_sha256'], 'Pinned engine changed')
    target, shadow, overlays = paths()
    need(all(map(vacant, (target, shadow, *overlays.values(), *(path.with_suffix('.gd.uid') for path in overlays.values())))),
         'Private fixture, campaign shadow or owned resource overlay is present')
    need(all(path.parent.is_dir() and not path.parent.is_symlink() for path in (target, *overlays.values())),
         'Private fixture or resource directory is unavailable')
    return stock['verify_cache']({'sandbox': str(BOX), 'cases': [{'level': LEVEL}]}, pre['campaign_index_sha256'])


def verify_overlay(pre, phase):
    target, shadow, overlays = paths()
    need(not target.is_symlink() and sha(target) == pre['fixture_sha256'] and vacant(shadow)
         and sha(ENGINE) == pre['engine_sha256']
         and all(sha(BOX/script) == digest for script,digest in pre['stock_native_sha256'].items()),
         'Private fixture, engine, replay script or campaign shadow differs')
    for name, path in overlays.items():
        if phase == 'prefix_search':
            need(path.is_file() and not path.is_symlink() and sha(path) == pre['driver_files'][name]['sha256'],
                 f'Installed observer differs: {name}')
        else:
            need(vacant(path) and vacant(path.with_suffix('.gd.uid')), f'Search overlay remains during stock replay: {name}')


def native(arm, stage_dir, label, pre, base, stock, holder, proof=None):
    phase = f'{arm}_search' if label == 'search' else 'replay'
    stage_dir.mkdir()
    target, _, overlays = paths()
    log = stage_dir / f'{label}.log'
    report_path = stage_dir / 'report.json'
    command = pre['command_templates'][phase]
    overrides = command['environment']
    substitutions = {'<pinned-godot>': str(ENGINE), '<private-project>': str(BOX),
                     '<absolute-fresh-search-report>': str(report_path), '<absolute-search-directory>': str(stage_dir),
                     '<exact-proof>': str(proof)}
    argv = [substitutions.get(argument, argument) for argument in command['argv']]
    need(not any(arg.startswith('<') for arg in argv), 'Unresolved frozen command placeholder')
    row = {'arm':arm, 'stage': label, 'status': 'incomplete', 'exit': None, 'argv': argv, 'environment': overrides,
           'timeout_s': command['timeout_s'], 'fixture_sha256': pre['fixture_sha256'],
           'cleared_environment': [*base['ENV_PREFIXES'], *base['ENV_NAMES']],
           'quiet_before_native': False, 'quiet_after_native': False}
    holder[label] = row
    temp = None
    try:
        stock['empty_godot_window']()
        row['quiet_before_native'] = True
        verify_overlay(pre, phase)
        row['fixture_sha256_before'] = sha(target)
        if phase == 'prefix_search':
            need(vacant(report_path), 'Search report output is already occupied')
            row['driver_sha256_before'] = {name: sha(path) for name, path in overlays.items()}
        elif proof is not None:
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
        verify_overlay(pre, phase)
        row['fixture_sha256_after'] = sha(target)
        if phase == 'prefix_search':
            row['driver_sha256_after'] = {name: sha(path) for name, path in overlays.items()}
        elif proof is not None:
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
        if phase == 'prefix_search':
            row['report_sha256'] = sha(report_path) if report_path.is_file() else None
        if phase == 'stock_search':
            solution = stage_dir / f'solution_{LEVEL}.json'
            row['proof_sha256'] = sha(solution) if solution.is_file() else None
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


def check_stock(directory, pre, receipt, shutdown, staged):
    controls = pre['controls']
    proof_path = directory/f'solution_{LEVEL}.json'
    proof, digest = staged['read_search'](proof_path, LEVEL, controls['three_star_cap'])
    lines = check_log(directory/'search.log', pre, shutdown)
    code = receipt['exit']
    need(code in (0,1) and receipt['proof_sha256']==digest and proof['hash']==''
         and proof['required']==controls['required'] and proof['removed']<=controls['counting_supply'] and proof['sims']>0,
         'Stock search mode, goal, proof or native exit differ')
    if proof['shots']:
        exact_shots(proof['shots'], controls['three_star_cap'])
    markers = [line for line in lines if line.startswith(('PASS level ', 'FAIL level '))]
    need(len(markers)==1 and [line for line in lines if line.startswith('solvability: ')]==
         [f'solvability: 1 level(s), {code} failure(s)'], 'Stock search status marker differs')
    shots, limit, removed, required, sims = (proof[k] for k in ('shots_used','three_star_max_shots','removed','required','sims'))
    if code==0:
        prefix = f'PASS level {LEVEL} 3★ in {shots} shot(s) (limit {limit}, {removed}/{required} removed, {sims} sims, '
        need(proof['solved'] is True and proof['stars']==3 and 0<shots<=len(proof['shots']) and removed>=required
             and re.fullmatch(re.escape(prefix)+r'\d+\.\ds\): .*',markers[0]), 'Stock strict search proof and PASS tally disagree')
    else:
        prefix = f'FAIL level {LEVEL} no solution within {limit} shots (best {removed}/{required} removed, {sims} sims, '
        need(proof['solved'] is False and proof['stars']==0 and re.fullmatch(re.escape(prefix)+r'\d+\.\ds\)',markers[0].strip()),
             'Stock bounded miss and FAIL tally disagree')
    return {'status':'stock_win' if code==0 else 'exhausted','proof_sha256':digest,'search_simulations':sims,
            'simulation_breakdown':'not_reported_by_stock_driver','shots_used':shots,'aim_count':len(proof['shots']),
            'search_removed':removed}, proof['shots']


def check_replay(directory, pre, receipt, proof, shots, provisional_counts, shutdown):
    lines = check_log(directory/'replay.log',pre,shutdown)
    packets = [line.removeprefix('REPLAY ') for line in lines if line.startswith('REPLAY ')]
    need(receipt['exit']==0 and len(packets)==1, 'Expected one clean stock replay terminal record')
    packet = json.loads(packets[0])
    counts, win = packet['removed'], packet['won']
    controls = pre['controls']
    need(set(packet) in ({'removed','won'},{'removed','won','unfired_prefix'}) and type(win) is bool
         and type(counts) is list and all(type(value) is int and 0<=value<=controls['counting_supply'] for value in counts),
         'Stock replay shape or counting supply differs')
    early = 'unfired_prefix' in packet
    if early:
        prefix = packet['unfired_prefix']
        need(type(prefix) is int and prefix==len(counts)+1<=len(shots) and not win,
             'Stock replay early-terminal record contradicts its aim count')
    else:
        need(len(counts)==len(shots) and (not win or counts[-1]>=controls['required']),
             'Stock replay aim count or terminal win is inconsistent')
    criteria = captured_outcome(counts, controls)
    crossing = next((i for i,count in enumerate(counts,1) if count>=controls['required']),None)
    monotone = counts==sorted(counts)
    goal_last = crossing==len(shots)
    criteria.update(all_fired=not early,strict_win=win,goal_first_on_last=goal_last,
                    nondecreasing=monotone,first_crossing=crossing)
    criteria['qualified'] &= not early and win and goal_last and monotone
    return {'native':packet,'criteria':criteria,'qualified':criteria['qualified'],'proof_sha256':sha(proof),
            'completed_prefixes':len(counts),'unfired_prefix_reported':early,'provisional_prefix_counts':provisional_counts,
            'prefix_counts_match_provisional':None if provisional_counts is None else counts==provisional_counts}


def prefix_search(folder, pre, stock, holder, base, check_prefix):
    _, _, installed = paths()
    overlays = folder/'overlays'
    overlays.mkdir()
    sidecars = [path.with_suffix('.gd.uid') for path in installed.values()]
    need(all(map(vacant,(*installed.values(),*sidecars))), 'Prefix resources or UID paths are occupied')
    created = {}
    try:
        with ExitStack() as stack:
            for name,target in installed.items():
                slot = overlays/name
                slot.mkdir()
                artifact = pre['driver_files'][name]
                stack.enter_context(stock['install_fixture'](slot, Path(artifact['source']),target,artifact['sha256']))
            receipt = native('prefix',folder/'search','search',pre,base,stock,holder)
    finally:
        for path in sidecars:
            if not vacant(path):
                need(path.is_file() and not path.is_symlink(), f'Unexpected owned resource sidecar: {path.name}')
                created[path.name] = sha(path)
                path.unlink()
        stock['json_write'](overlays/'cleanup.json', {'owned_resources_absent':all(map(vacant,installed.values())),
                                                     'owned_uid_files_removed':created})
    report = check_prefix(folder/'search',pre,receipt,stock['CLEANUP'])
    summary = {k:report[k] for k in ('status','prefix_counts','candidate_simulations','exact_replays','root_replays','search_simulations')}
    summary['report_sha256'] = receipt['report_sha256']
    return summary, report['shots']


def perform_arm(arm, directory, fixture, pre, row, mirror_count, stock, base, staged, check_prefix):
    row.update(status='incomplete',native={},cleanup={'status':'incomplete'})
    directory.mkdir()
    write = stock['json_write']
    final_status = 'incomplete'
    try:
        need(clean_cache(stock,pre)==mirror_count, 'Private pre-arm cache differs')
        need(sha(fixture)==pre['fixture_sha256'], 'Sealed exact fixture changed')
        with stock['install_fixture'](directory,fixture,paths()[0],pre['fixture_sha256']):
            proof = directory/'search'/f'solution_{LEVEL}.json'
            if arm=='stock':
                receipt = native(arm,directory/'search','search',pre,base,stock,row['native'])
                row['search'], shots = check_stock(directory/'search',pre,receipt,stock['CLEANUP'],staged)
                counts = None
            else:
                row['search'], shots = prefix_search(directory,pre,stock,row['native'],base,check_prefix)
                counts = row['search']['prefix_counts']
                if row['search']['status']=='provisional_win':
                    need(vacant(proof), 'Expected a fresh prefix replay proof path')
                    write(proof, {'schema':1,'seed':SEED,'level':LEVEL,'fixture_sha256':pre['fixture_sha256'],
                                  'required':pre['controls']['required'],'three_star_max_shots':pre['controls']['three_star_cap'],
                                  'source_report_sha256':row['search']['report_sha256'],'shots':shots})
                    row['search']['proof_sha256'] = sha(proof)
            if row['search']['status']=='exhausted':
                final_status = 'exhausted'
            else:
                expected = row['search']['proof_sha256']
                need(read(proof)['shots']==shots and sha(proof)==expected, 'Exact replay proof changed before invocation')
                replay = native(arm,directory/'replay','replay',pre,base,stock,row['native'],proof=proof)
                need(replay['proof_sha256_before']==expected==replay['proof_sha256_after'], 'Recorded exact proof changed during replay')
                row['replay'] = check_replay(directory/'replay',pre,replay,proof,shots,counts,stock['CLEANUP'])
                final_status = 'qualified' if row['replay']['qualified'] else 'nonqualifying'
    except ERRORS as error:
        row['error'] = str(error) or 'Interrupted'
        if isinstance(error,KeyboardInterrupt):
            raise
    finally:
        try:
            count = clean_cache(stock,pre)
            need(count==mirror_count and not list(directory.rglob('.*-userdata-*')), 'Private post-arm cache or XDG differed')
            row['cleanup'] = {'status':'complete','fixture_absent':True,'shadow_absent':True,'overlays_absent':True,
                              'user_data_removed':True,'quiet':True,'private_files_verified':count}
        except ERRORS as cleanup:
            row['cleanup']['error'] = str(cleanup) or 'Interrupted'
            if isinstance(cleanup,KeyboardInterrupt):
                raise
        finally:
            write(directory/'cleanup.json',row['cleanup'])
    if row['cleanup']['status']=='complete':
        row['status'] = final_status


def run(pre, stock, base):
    out = HERE/'run-1'
    out.mkdir()
    write = stock['json_write']
    terminal = {'status':'incomplete','exit':2,'pair_outcome':'incomplete','preflight':pre,'fixed_denominator':1,
                'arms':{arm:{'status':'blocked'} for arm in ARMS}}
    try:
        write(out/'preflight.json',pre)
        verified = clean_cache(stock,pre)
        terminal['private_files_verified'] = verified
        fixture = out/'fixture.input.json'
        shutil.copyfile(pre['fixture_source'],fixture)
        need(sha(fixture)==pre['fixture_sha256'], 'Sealed exact fixture copy differs')
        staged = runpy.run_path(str(STAGED))
        prefix = runpy.run_path(str(PREFIX))['check_search']
        prefix.__globals__.update(LEVEL=LEVEL,SEED=SEED)
        for arm in ARMS:
            row = terminal['arms'][arm] = {}
            perform_arm(arm,out/arm,fixture,pre,row,verified,stock,base,staged,prefix)
            need(row['cleanup']['status']=='complete', f'{arm} restoration failed')
        statuses = [terminal['arms'][arm]['status'] for arm in ARMS]
        if all(status in ('qualified','nonqualifying','exhausted') for status in statuses):
            outcomes = {(False,True):'only_prefix_qualifies',(True,True):'both_qualify',
                        (True,False):'only_stock_qualifies',(False,False):'neither_qualifies'}
            terminal.update(status='complete',exit=0,pair_outcome=outcomes[tuple(s=='qualified' for s in statuses)])
    except ERRORS as error:
        terminal['error'] = str(error) or 'Interrupted'
    finally:
        for arm,row in terminal['arms'].items():
            if row.get('status')=='blocked':
                row['reason'] = terminal.get('error', 'A preceding prerequisite or restoration failed')
        terminal['artifact_sha256'] = {p.relative_to(out).as_posix():sha(p) for p in sorted(out.rglob('*')) if p.is_file()}
        write(out/'terminal.json',terminal)
    return terminal['exit']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('preflight','run'))
    parser.add_argument('--revision',required=True)
    parser.add_argument('--manifest-sha256',required=True)
    args = parser.parse_args()
    try:
        need(sha(STOCK)=='11c0ef8f447bcfabc8fd276f7c5882b6bbd311fe04a5910bf9673841d570267a'
             and sha(BASE)=='a30427192b7ed6c0db883b18c521693ec44ccc782df854271eb3b5d2dcce5af8'
             and sha(PREFIX)=='cd51312c3840f7375d37556b32eca3046fb8c197ab4c8047c34cfa7a32993430',
             'Pinned host helper differs')
        stock, base = runpy.run_path(str(STOCK)),runpy.run_path(str(BASE))
        if args.action=='preflight':
            print(json.dumps(preflight(args.revision,args.manifest_sha256,base,stock),sort_keys=True),flush=True)
            return 0
        with base['lead_lock']():
            pre = preflight(args.revision,args.manifest_sha256,base,stock)
            signal.signal(signal.SIGTERM,stock['interrupted'])
            return run(pre,stock,base)
    except ERRORS as error:
        parser.exit(2, f'Transfer launcher: {error or "interrupted"}\n')


if __name__ == '__main__':
    raise SystemExit(main())
