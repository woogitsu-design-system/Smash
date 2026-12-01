#!/usr/bin/env python3
"""Verify the frozen aim and classify its single fresh stock replay offline."""

import argparse
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re
import struct

FROZEN = Path(__file__).resolve().parent.parent / '111-opening-solo-plan'
FREEZE_SHA = '15fd704342a100941c65b547574a4d279d34f1bae6ead8f40a943e8bc513fdd1'
SHUTDOWN = re.compile(r'ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.')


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


def record(raw, prefix):
    records = [decode(line[len(prefix):]) for line in raw.decode().splitlines() if line.startswith(prefix)]
    need(len(records) == 1 and type(records[0]) is dict, f'Expected one native {prefix.strip()} object')
    return records[0]


def aim_bits(point):
    need(type(point) is list and len(point) == 3 and all(type(value) in (int, float) and isfinite(value) for value in point),
         'Aim is not a finite typed XYZ triple')
    bits = struct.pack('>fff', *point)
    need(list(struct.unpack('>fff', bits)) == point, 'Aim does not round-trip as exact binary32')
    return bits.hex()


def typed_match(row, expected):
    return all(type(row.get(key)) is type(value) and row[key] == value for key, value in expected.items())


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
    for ref in (plan['fixture'], plan['proof'], *plan['inputs'].values()):
        need(digest(pinned[ref['path']]) == ref['sha256'], f"Plan input hash differs: {ref['path']}")
    fixture_sha, bits = plan['fixture']['sha256'], plan['known_aim']['binary32_be_hex']
    proof = decode(pinned[plan['proof']['path']])
    need(typed_match(proof, {'schema': 1, 'level': plan['level'], 'fixture_sha256': fixture_sha,
                            'ordered_aim_f32_be_hex': [bits]}) and type(proof['shots']) is list and len(proof['shots']) == 1
         and aim_bits(proof['shots'][0]) == aim_bits(plan['known_aim']['xyz_m']) == bits, 'Frozen exact one-aim proof differs')
    previous = plan['comparators']
    sweep = record(pinned['inputs/108-ordinary-probe.log'], 'FIRST_SHOT ')
    dwell = record(pinned['inputs/109-ordinary-dwell.log'], 'FIRST_SHOT_DWELL ')
    ranked = record(pinned['inputs/110-first-depth.log'], 'FIRST_DEPTH_PROFILE ')
    prior = previous['110_snapshot_same_aim']
    row = dwell['rows'][previous['109_fresh_same_aim']['ordinal'] - 1]
    prediction = ranked['candidates'][prior['ordinal'] - 1]
    need(sweep['fixture_sha256'] == dwell['fixture_sha256'] == ranked['fixture_sha256'] == fixture_sha
         and aim_bits(sweep['generated']['best_aim']) == aim_bits(row['aim']) == aim_bits(prediction['aim'])
         == aim_bits(ranked['known_aim']['aim']) == bits
         and sweep['generated']['best_removed'] == previous['108_fresh_batch_max']
         and row['completion']['removed'] == previous['109_fresh_same_aim']['completion']
         and row['batch_return']['removed'] == previous['109_fresh_same_aim']['batch_return']
         and prediction['removed'] == prior['predicted_removed'] and ranked['profile'] == [prior['profile_first']]
         and typed_match(ranked['known_aim'], {'ordinal': prior['ordinal'], 'rank': prior['rank'], 'exact_attempt': None})
         and ranked['stop'] == {'reason': prior['stop_reason'], 'before_rank': prior['stop_before_rank']},
         'Prior fresh sweep or untried stock prediction differs')
    for tag, log in (('109', '109-ordinary-dwell.log'), ('110', '110-first-depth.log')):
        terminal = decode(pinned[f'inputs/{tag}-terminal.json'])
        need(terminal['status'] == 'complete' and terminal['analysis']['raw_log_sha256'] == digest(pinned[f'inputs/{log}']),
             f'Prior #{tag} raw log receipt differs')
    return plan


def analyze(raw, native_exit, plan):
    need(type(native_exit) is int and native_exit == 0, f'Native exact solo capture incomplete: exit {native_exit}')
    lines = raw.decode().splitlines()
    banners = [line for line in lines if line.startswith('Godot Engine ')]
    need(len(banners) == 1 and banners[0].startswith(f"Godot Engine v{plan['engine']['version']} - "), 'Pinned engine banner differs')
    for line in map(str.lstrip, lines):
        if line.startswith(('SCRIPT ERROR:', 'ERROR:', 'Parse Error', 'FATAL')):
            need(SHUTDOWN.fullmatch(line), line)
    packet = record(raw, plan['command']['stdout_marker'])
    prior = plan['comparators']['110_snapshot_same_aim']
    exact = {'status': 'complete', 'seed': plan['seed'], 'level': plan['level'], 'fixture_sha256': plan['fixture']['sha256'],
             'aim_f32_be_hex': plan['known_aim']['binary32_be_hex'], 'prior_ordinal': prior['ordinal'], 'prior_rank': prior['rank']}
    need(packet.keys() == {*exact, 'aim', 'controls', 'replay'} and typed_match(packet, exact)
         and aim_bits(packet['aim']) == exact['aim_f32_be_hex'], 'Solo scope, aim provenance or controls differ')
    controls, replay = (packet[key] for key in ('controls', 'replay'))
    c = plan['controls']
    treatment = {'profile_goal_override': c['profile_goal_override'], 'profile_ammo_override': c['profile_ammo_override'],
                 'lite': True, 'bonus_shots': c['extra_shots']}
    need(type(controls) is dict and controls.keys() == {*treatment, 'energy_multiplier'} and typed_match(controls, treatment)
         and type(controls['energy_multiplier']) in (float, int) and controls['energy_multiplier'] == c['base_energy'],
         'Frozen opening controls differ')
    ammo, supply = c['profile_ammo_override'], c['counting_supply']
    fixed = {'simulations': 1, 'ok': True, 'shots_used': 1, 'queued_fired': 1, 'all_fired': True, 'required': supply,
             'total_shots': ammo, 'shots_left': ammo - 1, 'lite': True, 'bonus_shots': c['extra_shots']}
    other = {'flow', 'ready', 'ticks', 'stars', 'won', 'lost', 'removed', 'removed_ids', 'energy_multiplier'}
    need(type(replay) is dict and replay.keys() == {*fixed, *other} and typed_match(replay, fixed)
         and type(replay['energy_multiplier']) in (float, int) and replay['energy_multiplier'] == c['base_energy'],
         'Replay did not record one successful simulation with one actual and queued shot and the frozen ammo')
    ticks, removed, removed_ids = (replay[key] for key in ('ticks', 'removed', 'removed_ids'))
    need(type(ticks) is int and 1 <= ticks <= 6001 and type(removed) is int and 0 <= removed <= supply,
         'Replay ticks or counted removal total outside frozen bounds')
    need(type(removed_ids) is list and len(removed_ids) == removed
         and all(type(item) is str and item in c['counted_ids'] for item in removed_ids)
         and len(set(removed_ids)) == removed and removed_ids == sorted(removed_ids), 'Counted removal IDs differ from recorded count')
    ready = {'flow': 'READY', 'ready': True, 'won': False, 'lost': False, 'stars': 0}
    victory = {'flow': 'VICTORY', 'ready': False, 'won': True, 'lost': False, 'stars': 3}
    # Stock checks victory before the first over-limit tick, but READY uses the ordinary cap.
    need((ticks <= 6000 and removed < supply and typed_match(replay, ready))
         or (removed == supply and typed_match(replay, victory)),
         'Endpoint does not resolve as stock READY or coherent victory')
    fresh, predicted = (plan['decision'][key] for key in ('fresh_batch_count_matches', 'snapshot_prediction_count_matches'))
    result = 'fresh_batch_count_matches' if removed == fresh else 'snapshot_prediction_count_matches' if removed == predicted else 'different_observation'
    return {'status': 'complete', 'result': result, 'raw_log_sha256': digest(raw), 'native_exit': native_exit,
            'level': plan['level'], 'fixture_sha256': plan['fixture']['sha256'], 'aim': packet['aim'],
            'aim_f32_be_hex': exact['aim_f32_be_hex'], 'prior_ordinal': prior['ordinal'], 'prior_rank': prior['rank'],
            'replay': replay, 'fresh_batch_count_matches': removed == fresh, 'snapshot_prediction_count_matches': removed == predicted,
            'historical_f5_threshold_exceeded_for_this_aim': removed > c['max_passing_opening_count'],
            'historical_exact_first_depth_aim_available': False}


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
