#!/usr/bin/env python3
"""Recompute the done-to-return dwell evidence from an unchanged native log."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re
import struct

FROZEN = Path(__file__).resolve().parent.parent / '109-opening-dwell-plan'
FREEZE_SHA = 'acd59d9cb531e33ee3df089fdfc51cf893fa987cec50ab43c76f365467d4ce22'
SHUTDOWN = re.compile(r'ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.')
STATES = {'READY', 'VICTORY', 'DEFEAT'}
ENDPOINTS = ('completion', 'batch_return')
OBSERVATION_FIELDS = {'physics_frame', 'tick', 'load_valid', 'shots_used', 'flow', 'removed'}
MAXIMUM_FIELDS = {'best_removed', 'tie_count', 'first_ordinal', 'best_aim'}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return sha256(raw).hexdigest()


def unique_object(items):
    result = {}
    for key, value in items:
        need(key not in result, f'Duplicate JSON key {key}')
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique_object)


def aim_bits(point):
    need(type(point) is list and len(point) == 3 and all(type(value) in (int, float) and isfinite(value) for value in point),
         'Aim is not a finite typed XYZ triple')
    raw = struct.pack('>fff', *point)
    need(list(struct.unpack('>fff', raw)) == point, 'Aim does not round-trip as exact binary32')
    return raw.hex()


def marker(lines, prefix):
    packets = [decode(line[len(prefix):]) for line in lines if line.startswith(prefix)]
    need(len(packets) == 1 and type(packets[0]) is dict, f'Expected one native {prefix.strip()} object')
    return packets[0]


def typed_match(record, expected):
    return all(type(record.get(key)) is type(value) and record[key] == value for key, value in expected.items())


def checked_plan():
    freeze = (FROZEN / 'freeze-candidate.sha256').read_bytes()
    need(digest(freeze) == FREEZE_SHA, 'Scientific freeze differs')
    pinned = {}
    for line in freeze.decode().splitlines():
        expected, path = line.split(maxsplit=1)
        source = FROZEN / path
        need(path not in pinned and source.is_file() and not source.is_symlink(), f'Invalid frozen path {path}')
        raw = source.read_bytes()
        need(digest(raw) == expected, f'Frozen bytes differ: {path}')
        pinned[path] = raw
    plan = decode(pinned['plan.json'])
    for ref in (plan['fixture'], *plan['inputs'].values()):
        need(digest(pinned[ref['path']]) == ref['sha256'], f"Plan input hash differs: {ref['path']}")
    archive = plan['archived_108_return']
    stock = marker(pinned['inputs/108-ordinary-probe.log'].decode().splitlines(), 'FIRST_SHOT ')
    need(stock['fixture_sha256'] == plan['fixture']['sha256'] and stock['generated'] == archive['generated']
         and stock['known'] == archive['known'] == []
         and aim_bits(stock['generated']['best_aim']) == archive['first_max_aim_f32_be_hex'], 'Archived #108 aggregate differs')
    return plan


def check_endpoint(endpoint, tag, supply, ordinal):
    done = tag == 'completion'
    fields = OBSERVATION_FIELDS | ({'stop'} if done else set())
    need(type(endpoint) is dict and endpoint.keys() == fields, f'Row {ordinal}: malformed {tag} fields')
    tick, frame = endpoint['tick'], endpoint['physics_frame']
    need(type(tick) is int and 1 <= tick <= 6001 and type(frame) is int and frame >= tick,
         f'Row {ordinal}: invalid {tag} tick or physics frame')
    removed, flow = endpoint['removed'], endpoint['flow']
    need(endpoint['load_valid'] is True and type(endpoint['shots_used']) is int and endpoint['shots_used'] == 1
         and type(removed) is int and 0 <= removed <= supply and type(flow) is str and flow in STATES,
         f'Row {ordinal}: {tag} is not a resolved one-shot state with bounded count')
    if done:
        stop = 'ready' if flow == 'READY' else 'terminal'
        need(endpoint['stop'] == stop, f'Row {ordinal}: invalid scheduler completion reason')
        # The stock scheduler accepts a terminal state before applying its >6000 timeout.
        need(tick <= 6000 or stop == 'terminal', f'Row {ordinal}: scheduler READY completion after timeout')


def check_rows(rows, plan):
    lower, upper = plan['design']['generated_count_valid_range']
    need(type(rows) is list and lower <= len(rows) <= upper, 'Generated candidate count outside frozen range')
    width = plan['controls']['probe_batch_size']
    groups = [[] for _ in range((len(rows) + width - 1) // width)]
    for ordinal, row in enumerate(rows, 1):
        need(type(row) is dict and row.keys() == {'ordinal', 'batch', 'aim', *ENDPOINTS, 'dwell_physics_frames'},
             f'Row {ordinal}: malformed per-aim record')
        batch = (ordinal - 1) // width + 1
        need(typed_match(row, {'ordinal': ordinal, 'batch': batch}), f'Row {ordinal}: candidate or batch order differs')
        aim_bits(row['aim'])
        for endpoint in ENDPOINTS:
            check_endpoint(row[endpoint], endpoint, plan['controls']['counting_supply'], ordinal)
        first, returned = (row[endpoint] for endpoint in ENDPOINTS)
        steps = returned['tick'] - first['tick']
        frames = returned['physics_frame'] - first['physics_frame']
        delta = returned['removed'] - first['removed']
        need(steps >= 0 and type(row['dwell_physics_frames']) is int and row['dwell_physics_frames'] == frames == steps,
             f'Row {ordinal}: scheduler and frame opportunities differ')
        need(delta >= 0 and (steps > 0 or delta == 0), f'Row {ordinal}: impossible removal delta')
        groups[batch - 1].append(row)
    previous_return = -1
    for n, group in enumerate(groups, 1):
        finishes = [row['completion'] for row in group]
        final_tick = max(record['tick'] for record in finishes)
        final_frame = max(record['physics_frame'] for record in finishes)
        need(min(record['physics_frame'] for record in finishes) > previous_return
             and all(row['batch_return']['tick'] == final_tick and row['batch_return']['physics_frame'] == final_frame
                     for row in group), f'Batch {n}: return boundary does not match last completion')
        previous_return = final_frame
    return [len(group) for group in groups]


def maximum(rows, endpoint):
    highest = max(row[endpoint]['removed'] for row in rows)
    winners = [row for row in rows if row[endpoint]['removed'] == highest]
    first = winners[0]
    return {'best_removed': highest, 'tie_count': len(winners), 'first_ordinal': first['ordinal'], 'best_aim': first['aim'],
            'first_aim_f32_be_hex': aim_bits(first['aim'])}


def check_maximum(record, expected, *, has_ordinal):
    fields = MAXIMUM_FIELDS if has_ordinal else MAXIMUM_FIELDS - {'first_ordinal'} | {'count'}
    need(type(record) is dict and record.keys() == fields, 'Malformed emitted maximum')
    numeric = {key: expected[key] for key in fields - {'best_aim'}}
    need(typed_match(record, numeric) and aim_bits(record['best_aim']) == expected['first_aim_f32_be_hex'],
         'Emitted maximum, tie, first aim or ordinal differs from per-aim rows')


def summarize(rows, maxima, group_sizes, plan):
    archived = plan['archived_108_return']
    archived_bits = archived['first_max_aim_f32_be_hex']
    first, returned = (maxima[tag] for tag in ENDPOINTS)
    def describe(row):
        return {'ordinal': row['ordinal'], 'batch': row['batch'], 'aim_f32_be_hex': aim_bits(row['aim']),
                'completion_removed': row['completion']['removed'], 'batch_return_removed': row['batch_return']['removed'],
                'dwell_steps': row['dwell_physics_frames'], 'completion_first_maximizer': row['ordinal'] == first['first_ordinal'],
                'batch_return_first_maximizer': row['ordinal'] == returned['first_ordinal']}
    deltas = [row['batch_return']['removed'] - row['completion']['removed'] for row in rows]
    steps = [row['dwell_physics_frames'] for row in rows if row['dwell_physics_frames'] > 0]
    gains = [describe(row) for row, delta in zip(rows, deltas) if delta > 0]
    maximum_gain = returned['best_removed'] - first['best_removed']
    max_rows = [gain for gain in gains if maximum_gain > 0 and gain['batch_return_removed'] == returned['best_removed']]
    result = 'maximum_increase' if maximum_gain > 0 else 'row_gain_only' if gains else 'none_observed' if steps else 'no_opportunity'
    parity = {'generated_count_matches': len(rows) == archived['generated']['count'],
              'best_removed_matches': returned['best_removed'] == archived['generated']['best_removed'],
              'tie_count_matches': returned['tie_count'] == archived['generated']['tie_count'],
              'first_max_aim_matches': returned['first_aim_f32_be_hex'] == archived_bits}
    threshold = plan['controls']['max_passing_opening_count']
    return {'status': 'complete', 'result': result, 'generated_count': len(rows), 'batch_sizes': group_sizes,
            'candidate_count_drift': not parity['generated_count_matches'], 'maxima': maxima, 'maximum_gain': maximum_gain,
            'positive_opportunity_rows': len(steps), 'positive_dwell_step_range': [min(steps), max(steps)] if steps else None,
            'gain_row_count': len(gains), 'gained_rows': gains, 'maximum_contributing_rows': max_rows,
            'delta_histogram': {str(value): count for value, count in sorted(Counter(deltas).items())},
            'completion_f5_pass': first['best_removed'] <= threshold, 'batch_return_f5_pass': returned['best_removed'] <= threshold,
            'crosses_f5_threshold': first['best_removed'] <= threshold < returned['best_removed'],
            'archived_108_return': {**parity, 'aggregate_matches': all(parity.values()),
                                    'exact_aim_current_rows': [describe(row) for row in rows if aim_bits(row['aim']) == archived_bits],
                                    'full_list_order_parity_available': False,
                                    'archived_first_maximum_ordinal_available': False}}


def analyze(raw, native_exit, plan):
    need(type(native_exit) is int and native_exit == 0, f'Native opening dwell capture incomplete: exit {native_exit}')
    lines = raw.decode().splitlines()
    banners = [line for line in lines if line.startswith('Godot Engine ')]
    need(len(banners) == 1 and banners[0].startswith(f"Godot Engine v{plan['engine']['version']} - "), 'Pinned engine banner differs')
    for line in map(str.lstrip, lines):
        if line.startswith(('SCRIPT ERROR:', 'ERROR:', 'Parse Error', 'Level load failed:', 'One-shot simulation failed',
                            'Could not settle', 'Opening position has no solver candidates', 'FATAL')):
            need(SHUTDOWN.fullmatch(line), line)
    stock = marker(lines, 'FIRST_SHOT ')
    dwell = marker(lines, 'FIRST_SHOT_DWELL ')
    scope = {'level': plan['level'], 'fixture_sha256': plan['fixture']['sha256'],
             'profile_max_shots': plan['controls']['probe_profile_max_shots']}
    need(stock.keys() == {*scope, 'generated', 'known'} and typed_match(stock, scope | {'known': []}),
         'Stock-form probe scope or known-aim list differs')
    maxima_keys = {f'{tag}_maximum' for tag in ENDPOINTS}
    need(dwell.keys() == {*scope, *maxima_keys, 'archived_aim', 'status', 'rows'}
         and typed_match(dwell, scope | {'status': 'complete'}), 'Native dwell scope or completion status differs')
    rows = dwell['rows']
    group_sizes = check_rows(rows, plan)
    maxima = {tag: maximum(rows, tag) for tag in ENDPOINTS}
    for tag in ENDPOINTS:
        check_maximum(dwell[f'{tag}_maximum'], maxima[tag], has_ordinal=True)
    check_maximum(stock['generated'], {'count': len(rows), **maxima['batch_return']}, has_ordinal=False)
    result = summarize(rows, maxima, group_sizes, plan)
    archived = result['archived_108_return']
    native_archive = dwell['archived_aim']
    expected = {'ordinals': [row['ordinal'] for row in archived['exact_aim_current_rows']],
                'batch_return_maximum_matches': archived['first_max_aim_matches'],
                'archived_generated_parity': archived['aggregate_matches']}
    need(type(native_archive) is dict and native_archive.keys() == {'aim', *expected} and typed_match(native_archive, expected)
         and all(type(ordinal) is int for ordinal in native_archive['ordinals'])
         and aim_bits(native_archive['aim']) == plan['archived_108_return']['first_max_aim_f32_be_hex'],
         'Native archived-aim lookup differs from per-aim evidence')
    return result | {'raw_log_sha256': digest(raw), 'native_exit': native_exit}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--log', required=True, type=Path)
    parser.add_argument('--native-exit', required=True)
    args = parser.parse_args()
    try:
        raw = args.log.read_bytes()
        exit_code = int(args.native_exit) if args.native_exit.lstrip('-').isdigit() else args.native_exit
        result = analyze(raw, exit_code, checked_plan())
    except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError, struct.error) as error:
        print(json.dumps({'status': 'incomplete', 'error': str(error)}, sort_keys=True))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
