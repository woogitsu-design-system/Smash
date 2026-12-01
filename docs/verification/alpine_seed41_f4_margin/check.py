#!/usr/bin/env python3
"""Verify and recompute the frozen seed-41 F4 endpoint margin readback offline."""

import argparse
import csv
from decimal import Decimal
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import tarfile

HERE = Path(__file__).resolve().parent
PLAN_SHA = '6dd45fd97c66d99cef0086b4b0806330f112941e28b0854c41f858eadbf12104'
GENERATION = {
    'v0': ('measure/seed41/generation.json', 'df6b82e9a867e55c709b35761558a31f02d2227dff4913b502559ba7a4d34bce'),
    'spread': ('paired-41/generation.json', '68b8cdcb2861c9950a30fad3729bd3b658f7994923fca1b02daec4eb7b7c7462'),
}
LEDGER = ('Snack-smash/docs/verification/alpine_late_settle/ledger.json',
          '9cf70c33c32aa2527167db8a2e873c2405e167d1d706381585a48cb5fe7f9eae')
LONG = {
    9102: ('late-settle-preflight/stock-run-1/01-41-9102/long.log', '084d50e599f310778f174ce343be431ccc47719896bdda44d7df77fb94db21ce'),
    9105: ('late-settle-preflight/stock-run-1/02-41-9105/long.log', '0d6d4c208ea2e0e556cc8fccd8aef723d6a0d8c4dafac7ae27cbff19c9c5cb7d'),
    9118: ('late-settle-preflight/stock-run-1/04-41-9118/long.log', 'a729785cccd7498ded96c44e745bd24e28d0047a12f8f20741ddd10fdcbf9bc6'),
}
LEVELS = list(range(9100, 9120))
ENGINE = 'Godot Engine v4.6.stable.official.89cea1439 - https://godotengine.org'
GODOT_SHUTDOWN = re.compile(r'ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.')
STATS = ('horizontal_mm', 'vertical_mm', 'tilt_deg', 'removed_or_missing', 'damaged', 'state')
METRICS = ('stock_verdict', 'distance_3d_mm', *STATS)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return sha256(raw).hexdigest()


def checked_slots():
    manifest = (HERE / 'inputs.sha256').read_bytes()
    need(digest(manifest) == PLAN_SHA, 'Frozen plan manifest differs')
    pinned = {}
    for line in manifest.decode().splitlines():
        expected, name = line.split(maxsplit=1)
        raw = (HERE / name).read_bytes()
        need(digest(raw) == expected, f'Frozen {name} differs')
        pinned[name] = raw
    rows = list(csv.DictReader(io.StringIO(pinned['slots.tsv'].decode()), delimiter='\t'))
    keys = [(row['seed'], row['grammar'], row['level']) for row in rows]
    need(keys == [('41', grammar, str(level)) for grammar in GENERATION for level in LEVELS], 'Fixed 40 slots differ')
    return rows


def source_refs(rows):
    refs = dict([*GENERATION.values(), LEDGER, *LONG.values()])
    for row in rows:
        for name in ('fixture', 'short_log'):
            path, expected = (row[f'{name}_{key}'] for key in ('path', 'sha256'))
            previous = refs.setdefault(path, expected)
            need(previous == expected, f'Logical path has contradictory hashes: {path}')
    return refs


def live_bytes(root, refs):
    blobs = {}
    for name, expected in refs.items():
        raw = (root / name).read_bytes()
        need(digest(raw) == expected, f'Original source differs: {name}')
        blobs[expected] = raw
    return blobs


def archive_bytes(path, refs):
    blobs = {}
    expected = set(refs.values())
    with tarfile.open(path, 'r:gz') as archive:
        for member in archive:
            key = member.name
            need(member.isfile() and key in expected and key not in blobs and member.size <= 64 * 1024,
                 f'Unexpected archive member: {key}')
            with archive.extractfile(member) as stream:
                raw = stream.read()
            need(digest(raw) == key, f'Archived source differs: {key}')
            blobs[key] = raw
    need(blobs.keys() == expected, 'Archive source inventory differs')
    return blobs


def native_endpoint(raw, level, duration):
    lines = raw.decode().splitlines()
    need(lines.count(ENGINE) == 1, f'{level}: archived native engine banner differs')
    for line in map(str.lstrip, lines):
        if line.startswith(('SCRIPT ERROR:', 'ERROR:', 'Parse Error', 'FATAL')):
            need(GODOT_SHUTDOWN.fullmatch(line), f'{level}: operational native error: {line}')
    outcomes = [line for line in lines if line.startswith(('PASS level ', 'FAIL level '))]
    displacement = [line for line in lines if line.startswith('LAB level ')]
    summaries = [line for line in lines if line.startswith('stability:')]
    need(len(outcomes) == len(displacement) == len(summaries) == 1, f'{level}: incomplete native stability records')
    distance = re.fullmatch(rf'LAB level {level} max displacement (\d+\.\d{{2}}) mm', displacement[0])
    outcome = re.fullmatch(
        rf'(PASS|FAIL) level {level} stability: ([1-9]\d*) objects, {re.escape(duration)} s, '
        r'max move h=(\d+\.\d) mm v=(\d+\.\d) mm, max tilt (\d+\.\d{2}) deg, '
        r'removed=(\d+) damaged=(\d+) state=([A-Z_]+)(  worst=.*)?', outcomes[0])
    need(distance and outcome, f'{level}: unmatched native stability format')
    verdict, count, h, v, tilt, removed, damaged, state, worst = outcome.groups()
    passed = verdict == 'PASS'
    need((worst is None) == passed and summaries == [f'stability: 1 level(s), {int(not passed)} failure(s)'],
         f'{level}: contradictory native verdict and summary')
    result = dict(zip(METRICS, (verdict, distance[1], h, v, tilt, removed, damaged, state)))
    return result | {'object_count': int(count)}


def eligibility(endpoint):
    # Cutoffs are applied only to these archived fields and their published precision.
    distance = Decimal(endpoint['distance_3d_mm'])
    h, v, tilt = (Decimal(endpoint[key]) for key in STATS[:3])
    need(distance not in (10, 11) and h != 20 and v != 20 and tilt != 2, 'Rounded gate boundary is unresolved')
    guards = (max(h, v) < 20 and tilt < 2 and int(endpoint['removed_or_missing']) == int(endpoint['damaged']) == 0
              and endpoint['state'] == 'READY')
    baseline = endpoint['stock_verdict'] == 'PASS'
    need(baseline == (distance < 10 and guards), 'Printed gate fields disagree with native stock verdict')
    return baseline, distance < 11 and guards


def analyze(rows, blobs):
    for grammar, (_, sha) in GENERATION.items():
        generation = json.loads(blobs[sha])
        need(generation['seed'] == 41 and generation.get('grammar', 'v0') == grammar
             and [row['id'] for row in generation['levels']] == LEVELS, f'{grammar}: original generation cohort differs')
    distinct = {}
    per_grammar = {grammar: [] for grammar in GENERATION}
    for row in rows:
        level = int(row['level'])
        fixture = json.loads(blobs[row['fixture_sha256']])
        endpoint = native_endpoint(blobs[row['short_log_sha256']], level, '3.5')
        need(fixture['id'] == level and fixture['world'] == 'alpine' and len(fixture['products']) == endpoint['object_count']
             and all(row[name] == endpoint[name] for name in METRICS), f'{level}: fixture or frozen short readback differs')
        projection = eligibility(endpoint)
        key = (level, row['fixture_sha256'])
        old = distinct.setdefault(key, (endpoint, projection))
        need(old == (endpoint, projection), f'{level}: same fixture has differing archive readings')
        per_grammar[row['grammar']].append(projection)
    per_grammar['distinct_fixtures'] = [projection for _, projection in distinct.values()]
    totals = {name: {'denominator': len(cohort), 'stock_10mm': sum(row[0] for row in cohort),
                     'hypothetical_11mm': sum(row[1] for row in cohort)} for name, cohort in per_grammar.items()}
    need(totals == {'v0': {'denominator': 20, 'stock_10mm': 17, 'hypothetical_11mm': 19},
                    'spread': {'denominator': 20, 'stock_10mm': 17, 'hypothetical_11mm': 19},
                    'distinct_fixtures': {'denominator': 27, 'stock_10mm': 24, 'hypothetical_11mm': 26}},
         'Fixed-cohort totals differ from the frozen readback target')
    ledger = json.loads(blobs[LEDGER[1]])
    references = {case['level']: case for case in ledger['cases'] if case['seed'] == 41 and case['level'] in LONG}
    endpoints = []
    for level, (_, sha) in LONG.items():
        case = references[level]
        short, projection = distinct[(level, case['fixture_sha256'])]
        long = native_endpoint(blobs[sha], level, '20.0')
        old_short, = (entry for entry in case['endpoints'] if entry['ticks'] == 210)
        old_long, = (entry for entry in case['endpoints'] if entry['ticks'] == 1200)
        relevant_short_hashes = {row['short_log_sha256'] for row in rows if int(row['level']) == level
                                 and row['fixture_sha256'] == case['fixture_sha256']}
        need(relevant_short_hashes == {old_short['log_sha256']} and old_long['log_sha256'] == sha
             and short['distance_3d_mm'] == old_short['displacement_mm'] == old_long['displacement_mm'] == long['distance_3d_mm']
             and short == long and old_short['status'] == old_long['status'] == 'fail' and old_long['exit'] == 1,
             f'{level}: long-context or fixture provenance differs')
        endpoints.append({'level': level, 'fixture_sha256': case['fixture_sha256'], 'stock_10mm': projection[0],
                          'hypothetical_11mm': projection[1], 'short_mm': short['distance_3d_mm'],
                          'long_mm': long['distance_3d_mm'], 'long_inside_hypothetical_limit': eligibility(long)[1]})
    changed = [level for (level, _), (_, pair) in distinct.items() if not pair[0] and pair[1]]
    need(changed == [9102, 9105], 'Newly eligible exact fixtures differ')
    return {'status': 'verified', 'seed': 41, 'slot_count': len(rows), 'totals': totals, 'context_long_endpoints': endpoints,
            'threshold_adoption': False,
            'newly_eligible_downstream': [{'level': level, 'F5_F8': 'unmeasured_under_counterfactual'} for level in changed]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument('--source-root', type=Path, help='Read exact original tree-relative sources instead of the portable archive')
    inputs.add_argument('--archive', type=Path, default=HERE / 'sources.tar.gz', help='Path to portable exact sources archive')
    args = parser.parse_args()
    try:
        rows = checked_slots()
        refs = source_refs(rows)
        blobs = live_bytes(args.source_root, refs) if args.source_root else archive_bytes(args.archive, refs)
        result = analyze(rows, blobs)
    except (OSError, ValueError, TypeError, KeyError, tarfile.TarError) as error:
        print(json.dumps({'status': 'invalid_evidence', 'error': str(error)}, sort_keys=True))
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
