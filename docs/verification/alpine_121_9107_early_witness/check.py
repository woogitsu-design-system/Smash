#!/usr/bin/env python3
"""Verify the frozen first early-win witness or classify its stock replay log offline."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import struct

HERE = Path(__file__).resolve().parent
PLAN_SHA = 'b57266e9ec36c4e8f6e5056b99225d83875ab42790ddc5fbe12b1143c02c47d6'


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(ref):
    path = HERE / ref['path']
    need(path.is_file() and not path.is_symlink(), f'Pinned regular file missing: {path.name}')
    raw = path.read_bytes()
    need(sha256(raw).hexdigest() == ref['sha256'], f'Pinned SHA-256 differs: {path.name}')
    return raw


def bits(shots):
    encoded = [struct.pack('>fff', *point) for point in shots]
    need(all(list(struct.unpack('>fff', aim)) == point for point, aim in zip(shots, encoded)),
         'Aim coordinates fail exact binary32 round-trip')
    return [aim.hex() for aim in encoded]


def checked_plan():
    plan = json.loads(read({'path': 'plan.json', 'sha256': PLAN_SHA}))
    read(plan['fixture'])
    proof = json.loads(read(plan['proof']))
    trace = {name: read(ref) for name, ref in plan['trace_source'].items()}
    report = json.loads(trace['search-report.json'])
    row = report['depth_rows'][3]
    witness = row['witnesses']['first_predicted_early_win']
    expected = plan['witness']
    signature = expected['aim_f32_be_hex']
    need(row['depth'] == expected['row_depth'] == 4
         and row['predicted_rejections']['early_win'] == expected['predicted_early_win_count'] == 12
         and row['exact_rejections']['early_win'] == expected['exact_early_win_count'] == 0
         and witness['prefix_counts'] == expected['predicted_prefix_counts']
         and len(signature) == 4 and bits(witness['shots']) == bits(proof['shots']) == signature
         and all(bits(attempt['shots']) != signature for attempt in row['witnesses']['exact_attempts'])
         and proof['fixture_sha256'] == report['fixture_sha256'] == plan['fixture']['sha256']
         and proof['source_report_sha256'] == plan['trace_source']['search-report.json']['sha256'],
         'Frozen witness or proof does not match the recorded first early result')
    for tag, comparator in plan['comparators'].items():
        aims = bits(json.loads(read(comparator['proof']))['shots'])
        shared = [i for i, (a, b) in enumerate(zip(aims, signature), 1) if a == b]
        replay = read(comparator['replay']).decode()
        record = [json.loads(line[7:]) for line in replay.splitlines() if line.startswith('REPLAY ')]
        need(shared == comparator['shared_positions'] and aims == comparator['aim_f32_be_hex']
             and record == [comparator['independent_record']], f'Frozen {tag} comparator differs')
        if 'stage' in comparator:
            read(comparator['stage'])
    return plan


def classify(raw, native_exit, plan):
    need(native_exit == '0', f'Stock replay incomplete: native exit {native_exit}')
    lines = raw.decode().splitlines()
    version = plan['engine']['version']
    banners = [line for line in lines if line.startswith('Godot Engine ')]
    need(len(banners) == 1 and banners[0].startswith(f'Godot Engine v{version} - '), 'Stock replay engine banner differs')
    for line in map(str.lstrip, lines):
        if line.startswith(('SCRIPT ERROR:', 'ERROR:', 'Parse Error', 'Replay failed', 'Replay stalled', 'FATAL')):
            need(re.fullmatch(r'ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.', line), line)
    packets = [json.loads(line[7:]) for line in lines if line.startswith('REPLAY ')]
    need(len(packets) == 1 and type(packets[0]) is dict, 'Expected one stock REPLAY record')
    record = packets[0]
    needed = {'removed', 'won'}
    need(set(record) in (needed, needed | {'unfired_prefix'}) and type(record['won']) is bool,
         'Invalid stock replay fields')
    counts, win = record['removed'], record['won']
    q, supply = (plan['controls'][key] for key in ('required', 'counting_supply'))
    need(type(counts) is list and all(type(n) is int and 0 <= n <= supply for n in counts),
         'Replay counts exceed the frozen counting supply or are malformed')
    if 'unfired_prefix' in record:
        prefix = record['unfired_prefix']
        need(type(prefix) is int and prefix == len(counts) + 1 <= 4 and not win, 'Invalid unfired-prefix marker')
        status = 'early_terminal_nonwin'
    else:
        need(len(counts) == 4 and (not win or counts[-1] >= q), 'Inconsistent completed replay')
        status = 'complete_nonwin'
    crossing = next((i for i, count in enumerate(counts, 1) if count >= q), None)
    if win:
        status = 'strict_subwindow_win' if crossing == 4 else 'win_prior_crossing'
    predicted = plan['witness']['predicted_prefix_counts']
    return {'status': status, 'record': record, 'required': q, 'counting_supply': supply,
            'completed_prefixes': len(counts), 'attempted_prefixes': len(counts) + int('unfired_prefix' in record),
            'first_goal_crossing': crossing, 'nondecreasing': counts == sorted(counts),
            'predicted_prefix_counts': predicted, 'counts_match_prediction': counts == predicted,
            'differing_shared_prefixes': [i for i, (a, b) in enumerate(zip(counts, predicted), 1) if a != b],
            'raw_log_sha256': sha256(raw).hexdigest(), 'body_masks_observed': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay-log', type=Path)
    parser.add_argument('--native-exit')
    args = parser.parse_args()
    try:
        need((args.replay_log is None) == (args.native_exit is None), 'Provide both --replay-log and --native-exit')
        plan = checked_plan()
        result = {'status': 'frozen_inputs_verified', 'aim_f32_be_hex': plan['witness']['aim_f32_be_hex']}
        if args.replay_log is not None:
            result = classify(args.replay_log.read_bytes(), args.native_exit, plan)
    except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError, struct.error) as error:
        print(json.dumps({'status': 'incomplete', 'error': str(error)}, sort_keys=True))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
