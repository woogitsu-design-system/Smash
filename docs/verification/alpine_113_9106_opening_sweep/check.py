#!/usr/bin/env python3
"""Validate one stock FIRST_SHOT receipt and read back a sealed #108 pair offline."""

import argparse
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re
import struct

FROZEN = Path(__file__).resolve().parent.parent / '108-f5-opening-plan'
FREEZE_SHA = '44f6b0c643bc9800163a098cb4d085dcd6fc38dd0f3060f7056f489bed8efdd5'
ORDER = ('ordinary', 'exhaustive')
SHUTDOWN = re.compile(r'ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.')


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return sha256(raw).hexdigest()


def unique_object(items):
    result = {}
    for key, value in items:
        need(key not in result, f'Duplicate JSON key: {key}')
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique_object)


def classify(raw, exit_code, fixture_sha, plan, arm):
    need(type(exit_code) is int and exit_code == 0, f'Stock probe incomplete: native exit {exit_code}')
    lines = raw.decode().splitlines()
    banners = [line for line in lines if line.startswith('Godot Engine ')]
    need(len(banners) == 1 and banners[0].startswith(f"Godot Engine v{plan['engine']['version']} - "),
         'Stock probe engine banner differs')
    for line in map(str.lstrip, lines):
        if line.startswith(('SCRIPT ERROR:', 'ERROR:', 'Parse Error', 'Level load failed:', 'One-shot simulation failed',
                            'Could not settle', 'Opening position has no solver candidates', 'FATAL')):
            need(SHUTDOWN.fullmatch(line), line)
    records = [decode(line[11:]) for line in lines if line.startswith('FIRST_SHOT ')]
    need(len(records) == 1 and type(records[0]) is dict, 'Expected one native FIRST_SHOT record')
    record = records[0]
    expected = {'level': plan['level'], 'profile_max_shots': plan['controls']['probe_profile_max_shots'],
                'fixture_sha256': fixture_sha, 'known': []}
    need(record.keys() == {*expected, 'generated'} and all(type(record[k]) is type(v) and record[k] == v for k, v in expected.items()),
         'Probe fixture, level, shot budget or supplied-aim list differs')
    generated, controls = record['generated'], plan['controls']
    need(type(generated) is dict and generated.keys() == {'count', 'best_removed', 'tie_count', 'best_aim'},
         'Invalid generated aim summary')
    count, maximum, ties, aim = (generated[k] for k in ('count', 'best_removed', 'tie_count', 'best_aim'))
    need(all(type(v) is int for v in (count, maximum, ties)) and 1 <= count <= controls['max_candidates_on_34_bodies']
         and 0 <= maximum <= controls['counting_supply'] and 1 <= ties <= count, 'Probe count, maximum or ties out of bounds')
    need(type(aim) is list and len(aim) == 3 and all(type(v) in (float, int) and isfinite(v) for v in aim),
         'Invalid maximum aim coordinates')
    packed = struct.pack('>fff', *aim)
    need(list(struct.unpack('>fff', packed)) == aim, 'Maximum aim does not round-trip as exact binary32')
    old = plan['fixtures'][arm]['historical_profile']['counts'][0]
    return {'native': record, 'aim_f32_be_hex': packed.hex(), 'f5_threshold_pass': maximum <= controls['max_passing_opening_count'],
            'historical_opening_count': old, 'delta_from_historical': maximum - old, 'raw_log_sha256': digest(raw)}


def audit(run):
    freeze = (FROZEN / 'freeze.sha256').read_bytes()
    need(digest(freeze) == FREEZE_SHA, 'Scientific freeze differs')
    for line in freeze.decode().splitlines():
        expected, path = line.split(maxsplit=1)
        need(digest((FROZEN / path).read_bytes()) == expected, f'Frozen input differs: {path}')
    plan = decode((FROZEN / 'plan.json').read_bytes())
    terminal = decode((run / 'terminal.json').read_bytes())
    items = list(run.rglob('*'))
    need(all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in items), 'Linked or special archived artifact')
    paths = {p.relative_to(run).as_posix(): digest(p.read_bytes()) for p in items if p.is_file() and p.name != 'terminal.json'}
    need(paths == terminal['artifact_sha256'], 'Raw artifact inventory differs')
    need(terminal['order'] == list(ORDER) and set(terminal['arms']) == set(ORDER) and terminal['pair_denominator'] == 1,
         'Fixed arm order, inventory or denominator differs')
    pre = decode((run / 'preflight.json').read_bytes())
    need(pre == terminal['preflight'] and pre['freeze_sha256'] == FREEZE_SHA and pre['command'] == plan['command'],
         'Preflight receipt differs')
    outcomes = {}
    for arm in ORDER:
        folder = run / arm
        row = terminal['arms'][arm]
        if row['status'] == 'blocked':
            need(not folder.exists(), 'Blocked arm has native artifacts')
            continue
        need(row['status'] in {'incomplete', 'complete'}, 'Unknown arm disposition')
        cleanup = row['cleanup']
        native = row['native']
        need(decode((folder / 'receipt.json').read_bytes()) == row, 'Per-arm receipt differs')
        options = plan['command']
        substitution = {'<pinned-godot>': pre['engine'], '<private-project>': pre['sandbox']}
        need(native['argv'] == [substitution.get(arg, arg) for arg in options['argv']]
             and native['timeout_s'] == options['timeout_s_per_arm'] == 600
             and native['environment'] == options['environment'] == {}
             and native['cleared_environment'] == options['clear_env_prefixes'] + options['clear_env_names'],
             'Native argv, timeout or environment differs')
        if row['status'] == 'complete':
            pin = plan['fixtures'][arm]['level_9106.json']['sha256']
            need(cleanup['status'] == 'complete' and cleanup['fixture_absent'] and cleanup['shadow_absent']
                 and cleanup['user_data_removed'] and cleanup['quiet'] and native['quiet_before'] and native['quiet_after'],
                 'Complete arm lacks quiet/restored receipts')
            raw = (folder / 'probe.log').read_bytes()
            side = decode((folder / 'fixture.json').read_bytes())
            need(side['previous_sha256'] is None and side['restored'] and side['installed_sha256'] == pin,
                 'Complete arm lacks ownership restoration')
            observed = classify(raw, native['exit'], pin, plan, arm)
            need(observed == row['classification'] and digest(raw) == native['raw_log_sha256']
                 and digest((folder / 'level_9106.json').read_bytes()) == pin
                 and native['fixture_sha256_before'] == native['fixture_sha256_after'] == pin,
                 'Native classification or fixture receipt differs')
            outcomes[arm] = observed
    ordinary, exhaustive = (outcomes.get(arm) for arm in ORDER)
    if ordinary is None:
        expected = 'incomplete'
        need(terminal['arms']['exhaustive']['status'] == 'blocked', 'Exhaustive started without completed ordinary control')
    elif ordinary['f5_threshold_pass']:
        expected = 'control_not_confirmed'
        need(terminal['arms']['exhaustive']['status'] == 'blocked', 'Exhaustive started after failed ordinary control')
    elif exhaustive is None:
        expected = 'incomplete'
    else:
        expected = 'threshold_separation_retained' if exhaustive['f5_threshold_pass'] else 'threshold_separation_lost'
    exit_code = {'incomplete': 2, 'control_not_confirmed': 1}.get(expected, 0)
    need(terminal['status'] == expected and terminal['exit'] == exit_code, 'Paired outcome differs')
    return {'status': expected, 'arms': outcomes, 'terminal_sha256': digest((run / 'terminal.json').read_bytes())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir', required=True, type=Path)
    args = parser.parse_args()
    try:
        result = audit(args.run_dir.resolve())
    except (OSError, ValueError, TypeError, KeyError, OverflowError, struct.error) as error:
        print(json.dumps({'status': 'invalid_evidence', 'error': str(error)}, sort_keys=True))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
