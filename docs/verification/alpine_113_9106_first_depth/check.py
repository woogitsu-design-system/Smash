#!/usr/bin/env python3
"""Independently read back the frozen first-depth stock profiler trace."""

import argparse
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re
import struct

FROZEN = Path(__file__).resolve().parent.parent / '110-opening-profile-plan'
FREEZE_SHA = '1a5228d6b5a5d16375ddba577de40ddd384af0a7b5a06b57e0a5ef641d16d3af'
SHUTDOWN = re.compile(r'ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.')
STATES = {'READY', 'VICTORY', 'DEFEAT'}
PREDICTED = {'removed', 'won', 'lost', 'score', 'shots_used', 'all_fired'}
EXACT = PREDICTED | {'required', 'stars', 'flow', 'ticks', 'queued_fired'}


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


def marker(lines, prefix):
    records = [decode(line[len(prefix):]) for line in lines if line.startswith(prefix)]
    need(len(records) == 1 and type(records[0]) is dict, f'Expected one native {prefix.strip()} object')
    return records[0]


def aim_bits(point):
    need(type(point) is list and len(point) == 3 and all(type(value) in (int, float) and isfinite(value) for value in point),
         'Aim is not a finite typed XYZ triple')
    bits = struct.pack('>fff', *point)
    need(list(struct.unpack('>fff', bits)) == point, 'Aim does not round-trip as exact binary32')
    return bits.hex()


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
    fixture = decode(pinned[plan['fixture']['path']])
    plan_data = plan['controls']
    need(fixture['id'] == plan['level'] and len(fixture['products']) == plan_data['object_count'], 'Fixture scope differs')
    archive = plan['archived_fresh_aim']
    old = plan['historical_stock']
    sweep = marker(pinned['inputs/108-ordinary-probe.log'].decode().splitlines(), 'FIRST_SHOT ')
    dwell = marker(pinned['inputs/109-ordinary-dwell.log'].decode().splitlines(), 'FIRST_SHOT_DWELL ')
    terminal = decode(pinned['inputs/109-terminal.json'])
    row = dwell['rows'][archive['109_current_ordinal'] - 1]
    need(terminal['status'] == dwell['status'] == 'complete'
         and terminal['analysis']['raw_log_sha256'] == digest(pinned['inputs/109-ordinary-dwell.log'])
         and sweep['fixture_sha256'] == dwell['fixture_sha256'] == plan['fixture']['sha256']
         and aim_bits(sweep['generated']['best_aim']) == aim_bits(row['aim']) == aim_bits(archive['xyz_m']) == archive['binary32_be_hex']
         and sweep['generated']['best_removed'] == archive['sweep_max']
         and row['completion']['removed'] == archive['109_completion_removed']
         and row['batch_return']['removed'] == archive['109_batch_return_removed']
         and row['batch'] == archive['109_current_batch'] and row['dwell_physics_frames'] == archive['109_scheduler_dwell_steps'],
         'Archived #108/#109 point or observations differ')
    profile = re.search(r'removed-after-shot=(\[[\d, ]+\])\s+\((\d+) sims,', pinned['inputs/historical-stock-profile.log'].decode())
    need(profile and decode(profile[1]) == old['profile'] and old['profile'][0] == old['first_count']
         and int(profile[2]) == old['search_simulations_for_all_depths'], 'Historical full profile differs')
    return plan


def check_state(row, controls, shots, *, exact):
    removed, won, lost, score = (row[key] for key in ('removed', 'won', 'lost', 'score'))
    supply = controls['counting_supply']
    need(type(removed) is int and 0 <= removed <= supply and type(won) is bool and type(lost) is bool
         and not (won and lost) and (not won or removed == controls['effective_profile_goal'])
         and type(score) in (int, float) and isfinite(score)
         and type(row['shots_used']) is int and row['shots_used'] == shots and row['all_fired'] is True,
         'Invalid endpoint count, terminal flags, score or fired shot')
    if exact:
        flow = 'VICTORY' if won else 'DEFEAT' if lost else 'READY'
        ticks = row['ticks']
        need(typed_match(row, {'required': controls['effective_profile_goal'], 'queued_fired': shots, 'flow': flow})
             and type(ticks) is int and 1 <= ticks <= (6001 if won or lost else 6000)
             and type(row['stars']) is int and 0 <= row['stars'] <= 3,
             'Invalid exact goal, queued fire, terminal/READY flow, tick budget or stars')


def prediction_keys(row):
    return row['won'], row['removed'], row['score']


def candidates_and_ranks(record, controls):
    candidates = record['candidates']
    lower, upper = controls['generated_count_valid_range']
    need(type(candidates) is list and lower <= len(candidates) <= upper, 'Generated candidate count outside frozen range')
    for ordinal, row in enumerate(candidates, 1):
        need(type(row) is dict and row.keys() == PREDICTED | {'ordinal', 'aim'}
             and typed_match(row, {'ordinal': ordinal}), 'Generated ordinals or candidate shape differs')
        aim_bits(row['aim'])
        check_state(row, controls, 1, exact=False)
    need(len({tuple(row['aim']) for row in candidates}) == len(candidates), 'Generated exact aims are duplicated')
    ranks = record['ranked_ordinals']
    need(type(ranks) is list and all(type(n) is int for n in ranks)
         and sorted(ranks) == list(range(1, len(candidates) + 1)), 'Native ranks are not a permutation of generated candidates')
    ranked = [candidates[ordinal - 1] for ordinal in ranks]
    keys = [prediction_keys(row) for row in ranked]
    need(all(first >= second for first, second in zip(keys, keys[1:])), 'Native ranks violate the stock prediction comparator')
    return candidates, ranked


def traversal(record, ranked, controls):
    attempts, skipped, stop = (record[key] for key in ('exact_attempts', 'skipped_predicted_loss_ranks', 'stop'))
    cap, beam = controls['max_exact_attempts'], controls['beam_width']
    need(type(attempts) is list and len(attempts) <= cap and type(skipped) is list and all(type(n) is int for n in skipped)
         and type(stop) is dict and stop.keys() == {'reason', 'before_rank'}, 'Malformed exact attempts, skips or stop witness')
    retained, consumed = 0, 0
    expected_skips = []
    expected_stop = {'reason': 'candidate_list_exhausted', 'before_rank': None}
    for rank, candidate in enumerate(ranked, 1):
        if consumed >= cap or retained >= beam:
            expected_stop = {'reason': 'attempt_cap' if consumed >= cap else 'beam_full', 'before_rank': rank}
            break
        if candidate['lost'] and not candidate['won']:
            expected_skips.append(rank)
            continue
        need(consumed < len(attempts), f'Missing stock exact attempt at rank {rank}')
        exact = attempts[consumed]
        need(type(exact) is dict and exact.keys() == EXACT | {'rank', 'ordinal', 'aim'}
             and typed_match(exact, {'rank': rank, 'ordinal': candidate['ordinal']})
             and aim_bits(exact['aim']) == aim_bits(candidate['aim']), 'Exact attempt rank, ordinal or aim differs')
        check_state(exact, controls, 1, exact=True)
        consumed += 1
        if exact['won']:
            expected_stop = {'reason': 'exact_win', 'before_rank': None}
            break
        retained += int(not exact['lost'])
    need(consumed == len(attempts) and skipped == expected_skips and typed_match(stop, expected_stop),
         'Exact traversal, visited predicted losses or native stop differs')
    return attempts, expected_skips, expected_stop


def read_profile(record, attempts, plan):
    first_max = max(attempts, key=lambda row: row['removed'], default=None)
    expected = [first_max['removed']] if first_max is not None else []
    profile = record['profile']
    need(type(profile) is list and all(type(n) is int for n in profile) and profile == expected,
         'Profile differs from the first strict maximum of actual exact attempts')
    left = record['profile_left']
    need(type(left) is list and len(left) == len(expected), 'Stock profile-left depth differs')
    if not left:
        return first_max, None
    fixture = decode((FROZEN / plan['fixture']['path']).read_bytes())
    allowed = {f"{item['id']}:{item['product_id']}": item['id'] for item in fixture['products']}
    tokens, = left
    need(type(tokens) is list and all(type(value) is str and value in allowed for value in tokens)
         and len(tokens) == len(set(tokens)), 'Stock profile-left roster contains a duplicate or non-authored item')
    target_ids = set(plan['controls']['counted_ids'])
    surviving = [allowed[token] for token in tokens if allowed[token] in target_ids]
    return first_max, {'roster': tokens, 'counted_ids_still_listed': surviving,
                       'counted_remainder_matches': len(surviving) + expected[0] == len(target_ids),
                       'matched_independent_per_attempt_roster': False}


def known_aim(record, candidates, ranked, attempts, skipped, plan):
    archived = plan['archived_fresh_aim']
    bits = archived['binary32_be_hex']
    candidate = next((row for row in candidates if aim_bits(row['aim']) == bits), None)
    ordinal = candidate['ordinal'] if candidate is not None else None
    rank = next((i for i, row in enumerate(ranked, 1) if row['ordinal'] == ordinal), None)
    attempted = next((i for i, row in enumerate(attempts, 1) if row['rank'] == rank), None)
    emitted = record['known_aim']
    expected = {'f32_be_hex': bits, 'ordinal': ordinal, 'rank': rank, 'exact_attempt': attempted}
    need(type(emitted) is dict and emitted.keys() == {*expected, 'aim'} and typed_match(emitted, expected)
         and aim_bits(emitted['aim']) == bits, 'Archived native aim locator differs')
    if candidate is None:
        disposition = 'absent'
    elif rank in skipped:
        disposition = 'visited_predicted_loss_skip'
    elif attempted is None:
        disposition = 'generated_but_not_reached'
    else:
        disposition = 'exact_attempted'
    exact = attempts[attempted - 1] if attempted is not None else None
    return {'disposition': disposition, **expected, 'prediction': candidate, 'exact': exact,
            'exact_matches_archived_fresh_five': exact['removed'] == archived['sweep_max'] if exact is not None else None}


def analyze(raw, native_exit, plan):
    need(type(native_exit) is int and native_exit == 0, f'Native opening profile capture incomplete: exit {native_exit}')
    lines = raw.decode().splitlines()
    banners = [line for line in lines if line.startswith('Godot Engine ')]
    need(len(banners) == 1 and banners[0].startswith(f"Godot Engine v{plan['engine']['version']} - "), 'Pinned engine banner differs')
    for line in map(str.lstrip, lines):
        if line.startswith(('SCRIPT ERROR:', 'ERROR:', 'Parse Error', 'Incomplete stock first-depth', 'Frozen profile fixture', 'FATAL')):
            need(SHUTDOWN.fullmatch(line), line)
    record = marker(lines, 'FIRST_DEPTH_PROFILE ')
    scope = {'status': 'complete', 'seed': plan['seed'], 'level': plan['level'], 'fixture_sha256': plan['fixture']['sha256']}
    need(record.keys() == {*scope, 'controls', 'root', 'candidates', 'ranked_ordinals', 'skipped_predicted_loss_ranks',
                           'exact_attempts', 'stop', 'charges', 'profile', 'profile_left', 'known_aim'} and typed_match(record, scope),
         'Native profile scope or status differs')
    c = plan['controls']
    controls = {'depth_limit': 1, 'lite': True, 'profile_goal_override': c['profile_goal_override'],
                'profile_ammo_override': c['profile_arg_max_shots'], 'draft_required': c['ordinary_required'],
                'counting_supply': c['counting_supply'], 'beam': c['beam_width'], 'offsets': c['offsets_per_body'],
                'batch_size': c['batch_size'], 'max_candidates': c['candidate_cap'], 'jitter_seed': c['jitter_seed']}
    packet = record['controls']
    need(type(packet) is dict and packet.keys() == {*controls, 'jitter'} and typed_match(packet, controls)
         and type(packet['jitter']) in (int, float) and packet['jitter'] == c['jitter'], 'Native stock controls differ')
    root = record['root']
    need(type(root) is dict and root.keys() == EXACT and typed_match(root, {'removed': 0, 'won': False, 'lost': False, 'stars': 0}),
         'Root is not the stock exact zero-shot zero-removal sample')
    check_state(root, c, 0, exact=True)
    candidates, ranked = candidates_and_ranks(record, c)
    attempts, skipped, stop = traversal(record, ranked, c)
    charges = {'root': 1, 'candidate': len(candidates), 'exact': len(attempts), 'total': 1 + len(candidates) + len(attempts)}
    need(type(record['charges']) is dict and record['charges'].keys() == charges.keys() and typed_match(record['charges'], charges),
         'First-depth root, candidate, exact or total charges differ')
    chosen, roster = read_profile(record, attempts, plan)
    count = chosen['removed'] if chosen is not None else None
    old = plan['historical_stock']['first_count']
    return {'status': 'complete', 'raw_log_sha256': digest(raw), 'native_exit': native_exit,
            'candidate_count': len(candidates), 'candidate_count_drift': len(candidates) != plan['archived_fresh_aim']['generated_count'],
            'ranked_ordinals': record['ranked_ordinals'], 'skipped_predicted_loss_ranks': skipped,
            'attempted_ranks': [row['rank'] for row in attempts], 'stop': stop, 'charges': charges,
            'profile_first_count': count, 'first_maximizing_exact_rank': chosen['rank'] if chosen is not None else None,
            'profile_left': roster, 'historical_stock_first_count': old,
            'current_count_matches_historical_four': count == old if count is not None else None,
            'archived_fresh_aim': known_aim(record, candidates, ranked, attempts, skipped, plan),
            'historical_stock_ranking_available': False, 'historical_fresh_whole_list_parity_available': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--log', required=True, type=Path)
    parser.add_argument('--native-exit', required=True)
    args = parser.parse_args()
    try:
        exit_code = int(args.native_exit) if args.native_exit.lstrip('-').isdigit() else args.native_exit
        result = analyze(args.log.read_bytes(), exit_code, checked_plan())
    except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError, struct.error) as error:
        print(json.dumps({'status': 'incomplete', 'error': str(error)}, sort_keys=True))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
