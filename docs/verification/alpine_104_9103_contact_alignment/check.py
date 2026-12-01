"""Verify the archived p32 alignment experiment without running Godot."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent
ARMS = ['neutral', 'minus', 'plus']
PROFILE = re.compile(r'^PROFILE L9103 objects=36 counting=8 required=7 stars=6/9\s+'
                     r'removed-after-shot=(\[[^\]\n]*\])\s+\((\d+) sims, (\d+)s\)', re.MULTILINE)
F4 = re.compile(r'^(PASS|FAIL) level 9103 stability: 36 objects, ([\d.]+) s, '
                r'max move h=([\d.]+) mm v=([\d.]+) mm, max tilt ([\d.]+) deg, '
                r'removed=(\d+) damaged=(\d+) state=(\S+)(?:  worst=(.*))?$', re.MULTILINE)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(name):
    return json.loads((ROOT / name).read_bytes())


def digest(name):
    return sha256((ROOT / name).read_bytes()).hexdigest()


def gates(counts, q, target):
    first = next((i for i, v in enumerate(counts, 1) if q > 0 and v >= q), None)
    opening = counts[0] if counts else None
    f5 = q >= 1 and opening is not None and 100 * opening <= 65 * q
    in_window = None if first is None else target - 1 <= first <= target + 1
    compare = 'unobserved_crossing' if first is None else ('in_window' if in_window else 'out_of_window')
    return {'q': q, 'opening': opening, 'f5_pass': f5, 'first_crossing': first, 'crossing_in_window': in_window,
            'first_profile_gate': 5 if not f5 else (6 if in_window is False else None),
            'f6_comparison': compare if f5 else 'not_reached_after_f5'}



def check_static_manifests(repo, pre):
    aliases = {'input/level_9103.json': 'neutral/level_9103.json',
               'level_9103_minus.json': 'minus/level_9103.json', 'level_9103_plus.json': 'plus/level_9103.json'}
    prior = 'docs/verification/alpine_104_9103_support_feasibility/evidence/'
    for manifest in ('static-freeze.sha256', 'static-results.sha256'):
        for line in (ROOT / manifest).read_text().splitlines():
            expected, name = line.split(maxsplit=1)
            if name.startswith('source/'):
                continue
            mapped = aliases.get(name, name)
            if (ROOT / mapped).is_file():
                actual = digest(mapped)
            elif repo is not None and name.startswith('input/'):
                blob = f"{pre['revision']}:{prior}{name}"
                data = subprocess.check_output(['git', '-C', str(repo), 'show', blob])
                actual = sha256(data).hexdigest()
            elif name.startswith('input/'):
                continue
            else:
                raise ValueError(f'Missing static evidence: {name}')
            need(actual == expected, f'Static manifest readback differs: {name}')


def check_source(repo, pre):
    def git(*args):
        return subprocess.check_output(['git', '-C', str(repo), *args])
    need(not git('diff', '--name-only', pre['source_revision'], pre['revision'], '--', '.', ':!docs')
         and not git('diff', '--name-only', pre['archived_runtime_revision'], pre['revision'], '--',
                     *pre['runtime_equality_paths']), 'Runtime source equality differs')
    for name, expected in pre['native_source_sha256'].items():
        need(sha256(git('show', f"{pre['revision']}:{name}")).hexdigest() == expected, f'Native source differs: {name}')
    for line in (ROOT / 'static-freeze.sha256').read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        if name.startswith('source/'):
            blob = f"{pre['archived_static_source_revision']}:{name.removeprefix('source/')}"
            need(sha256(git('show', blob)).hexdigest() == expected, f'Static source differs: {name}')


def check_stage(arm, part, stage, plan, fixture_sha):
    name = f'{arm}/{part}.log'
    text = (ROOT / name).read_text()
    need(digest(name) == stage['log_sha256'] and stage['arm'] == arm and stage['stage'] == part and stage['user_data_removed']
         and stage['fixture_sha256'] == stage['fixture_sha256_before'] == stage['fixture_sha256_after'] == fixture_sha,
         f'Native receipt mismatch: {name}')
    banner = f"Godot Engine v{plan['engine_version']} - "
    need([line.startswith(banner) for line in text.splitlines() if line.startswith('Godot Engine ')] == [True],
         f'Engine banner differs: {name}')
    for line in text.splitlines():
        if line.startswith(('ERROR:', 'SCRIPT ERROR', 'Parse Error', 'FATAL')):
            need(re.fullmatch(r'ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.', line),
                 f'Unexpected native error: {name}')
    metrics = stage['metrics']
    if part == 'profile':
        rows = PROFILE.findall(text)
        need(len(rows) == 1 and stage['exit'] == 0 and stage['status'] == 'complete', f'Incomplete profile: {name}')
        payload, sims, seconds = rows[0]
        counts = json.loads(payload)
        need(counts == metrics['counts'] and int(sims) == metrics['simulations']
             and int(seconds) == metrics['reported_elapsed_seconds'] and counts == sorted(counts), f'Profile readback differs: {name}')
        supply, target, fixed = (plan[key] for key in ('counting_supply', 'target', 'fixed_q'))
        depth = target - 2
        depth_count = counts[depth - 1] if len(counts) >= depth else (supply if supply in counts else None)
        provenance = 'observed' if len(counts) >= depth else ('unobserved' if depth_count is None else 'saturated')
        q = min(supply - 1, counts[min(target, len(counts)) - 1]) if counts else 0
        expected = {'stock': gates(counts, q, target), 'fixed': gates(counts, fixed, target), 'depth': depth,
                    'removed_at_depth': depth_count, 'depth_provenance': provenance, 'profile_nondecreasing': True}
        need(expected == stage['derived'], f'Derived profile gates differ: {name}')
        return
    rows = F4.findall(text)
    displacement = re.findall(r'^LAB level 9103 max displacement ([\d.]+) mm$', text, re.MULTILINE)
    need(len(rows) == 1 and len(displacement) == 1, f'Missing F4 record: {name}')
    verdict, seconds, h, v, tilt, removed, damaged, flow, worst = rows[0]
    need(seconds == ('3.5' if part == 'short' else '20.0') and stage['exit'] == int(verdict == 'FAIL')
         and stage['status'] == verdict.lower(), f'Unexpected F4 endpoint: {name}')
    need(metrics == {'status': verdict.lower(), 'displacement_mm': displacement[0], 'horizontal_mm': h,
                     'vertical_mm': v, 'tilt_degrees': tilt, 'removed_or_missing': int(removed), 'damaged': int(damaged),
                     'flow_state': flow, 'worst_component_item': worst or None}, f'F4 readback differs: {name}')


def verify(repo):
    pre, plan, static, ledger = map(read, ('preflight.json', 'native-plan.json', 'static-result.json', 'ledger.json'))
    need(plan['arm_order'] == [x['arm'] for x in ledger['arms']] == ARMS and ledger['status'] == 'complete'
         and digest('static-freeze.sha256') == plan['static_freeze_sha256'] == static['freeze_sha256']
         and digest('static-results.sha256') == plan['static_results_sha256']
         and digest('native-plan.json') == pre['native_plan_sha256'], 'Preflight or static provenance differs')
    check_static_manifests(repo, pre)
    if repo is not None:
        check_source(repo, pre)
    neutral = read('neutral/level_9103.json')
    for summary, case in zip(ledger['arms'], pre['cases'], strict=True):
        arm, fixture_sha = summary['arm'], summary['fixture_sha256']
        raw = read(case['fixture'])
        receipt = read(f'{arm}/receipt.json')
        fixed, = (item for item in raw['products'] if item['id'] == 'p32')
        witness = static['arms'][arm]
        need(digest(case['fixture']) == fixture_sha == receipt['fixture_sha256'] == case['fixture_sha256'] == witness['fixture_sha256']
             and fixed['position'] == case['position_m'] == receipt['position_m'] == witness['position_m']
             and witness['eligible'] and receipt['status'] == summary['status'], f'Fixture differs: {arm}')
        fixed['position'][0] = -0.600
        need(raw == neutral and receipt['restoration']['restored'] and receipt['cleanup']['status'] == 'complete'
             and all(receipt['cleanup'][key] for key in ('fixture_absent','shadow_absent','user_data_removed','quiet')),
             f'Board invariants or cleanup mismatch: {arm}')
        stages = receipt['stages']
        stable = all(stages[key]['status'] == 'pass' for key in ('short', 'long'))
        need(stable == ('profile' in stages) == (summary['profile'] is not None), f'Unexpected F4 gate: {arm}')
        for part, stage in stages.items():
            check_stage(arm, part, stage, plan, fixture_sha)
        need(all(stages[key]['metrics'] == summary['f4'][key] for key in ('short', 'long'))
             and (not stable or (stages['profile']['metrics'] == summary['profile'] and stages['profile']['derived'] == summary['derived'])),
             f'Ledger and raw log differ: {arm}')
        profile = summary['profile']
        print(arm, 'F4', (summary['f4']['short']['displacement_mm'], summary['f4']['long']['displacement_mm']),
              'profile', profile['counts'] if profile else 'unreached', 'sims', profile['simulations'] if profile else None)
    need(ledger['actual_native_processes'] == sum(2 + (row['profile'] is not None) for row in ledger['arms'])
         and ledger['arms'][0]['profile']['counts'] == plan['archived_neutral']['profile'], 'Terminal count or neutral parity differs')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, help='Also verify source equality and source blobs from this Git checkout')
    args = parser.parse_args()
    try:
        verify(args.repo)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(2, f'Archive error: {error}\n')


if __name__ == '__main__':
    main()
