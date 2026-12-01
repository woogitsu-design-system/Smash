"""Verify the archived static result without running the candidate search."""

import argparse
import ast
from collections import Counter
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / 'evidence'
FREEZE_SHA = 'c2fbac4d4c8ebd223bab73a2035606548ed4212e630032e9809422caf663c2db'
RESULT_SHA = '83816432d7d9ecfbc9f7efb2db2bc7f0482f13c4a7bdde0c9cb9d8a953ef9bf3'


def digest(data):
    return sha256(data).hexdigest()


def read(name):
    return json.loads((EVIDENCE / name).read_bytes())


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def verify(repo):
    plan, result = read('preselection.json'), read('result.json')
    freeze = (EVIDENCE / 'preselection.sha256').read_bytes()
    require(digest(freeze) == result['freeze_sha256'] == FREEZE_SHA, 'Frozen manifest changed')
    require(digest((EVIDENCE / 'result.json').read_bytes()) == RESULT_SHA, 'Result differs from original run')
    source_count = 0
    for line in freeze.decode().splitlines():
        expected, name = line.split(maxsplit=1)
        if name.startswith('source/'):
            if repo is None:
                continue
            blob = f"{plan['static_source_revision']}:{name.removeprefix('source/')}"
            data = subprocess.check_output(['git', '-C', str(repo), 'show', blob])
            source_count += 1
        else:
            data = (EVIDENCE / name).read_bytes()
        require(digest(data) == expected, f'Frozen {name} differs')

    raw, generation = read('input/level_9103.json'), read('input/generation.json')
    criteria = plan['expected_control']
    entry = next(row for row in generation['levels'] if row['id'] == plan['level'])
    recipes = ast.literal_eval(ast.parse((EVIDENCE / 'input/chapter_03.py').read_text()).body[0].value)
    archived = next(row for row in read('input/archived-profiles.json')['rows']
                    if (row['seed'], row['level'], row['arm']) == (104, 9103, 'spread'))
    profile = (EVIDENCE / 'input/profile.log').read_bytes()
    match = re.search(rb'removed-after-shot=(\[[^\]]*\])', profile)
    require(generation['seed'] == plan['seed'] == 104 and generation['grammar'] == plan['grammar'] == 'spread'
            and len(recipes) == 20 and raw['id'] == plan['level'] == entry['id'] == 9103
            and entry['target'] == criteria['target'] == 5
            and entry['visibility'] == criteria['minimum_visibility']
            and entry['nearest_campaign'] == criteria['nearest_campaign']
            and archived['fixture_sha256'] == digest((EVIDENCE / 'input/level_9103.json').read_bytes())
            and archived['profile_log_sha256'] == digest(profile)
            and match is not None and json.loads(match[1]) == archived['profile'] == criteria['profile'],
            'Historical control disagrees with provenance')
    goal_products = set(raw['goal']['product_ids'])
    targets = [row for row in raw['products'] if row.get('counts_for_goal', True)
               and not row.get('protected', False) and row['product_id'] in goal_products]
    donor = next(row for row in targets if row['id'] == plan['donor'])
    others_xz = [(row['position'][0], row['position'][2]) for row in targets if row is not donor]

    def clearance(x, z):
        return round(min((x - px) ** 2 + (z - pz) ** 2 for px, pz in others_xz), 10)

    rows = result['records']
    counts = Counter(row['verdict'] for row in rows)
    old_x, _, old_z = donor['position']
    old_d2 = clearance(old_x, old_z)
    require(result['status'] == 'no_eligible_placement' and result['selected'] is None
            and result['old_position_m'] == donor['position'] and result['old_clearance_squared_m2'] == old_d2
            and len(targets) == criteria['supply'] == archived['supply'] == 8
            and [row['rank'] for row in rows] == list(range(1, 25))
            and result['inspected'] == plan['clearance_improving_rank_cap'] == 24
            and result['counts'] == counts == {'G1_footprint_precheck': 11, 'G1': 8, 'G2': 1, 'visibility_caliper': 4},
            'Ordered attempt accounting differs')
    rank_key = lambda row: (-row['nearest_target_squared_m2'], -row['z_m'], abs(row['x_m']), row['x_m'])
    require(rows == sorted(rows, key=rank_key) and len({(row['x_m'], row['z_m']) for row in rows}) == len(rows)
            and all(hypot(row['x_m'], row['z_m']) <= raw['platform']['radius']
                    and clearance(row['x_m'], row['z_m']) == row['nearest_target_squared_m2'] > old_d2 for row in rows),
            'Recorded rank ordering or clearance differs')
    legal = [row for row in rows if row['verdict'] == 'visibility_caliper']
    require([row['rank'] for row in legal] == result['eligible_stock_gate_ranks'] == [5, 10, 12, 18]
            and all(row['authored_supports'] == [] and row['dependencies_removed'] == [plan['removed_dependency']]
                    and row['dependencies_added'] == [] and row['visibility'] >= 0.3
                    and row['visibility_delta'] == row['visibility'] - entry['visibility']
                    and abs(row['visibility_delta']) > plan['visibility_caliper_absolute'] for row in legal),
            'The recorded legal candidates disagree with the matching rule')
    best = min(legal, key=lambda row: abs(row['visibility_delta']))
    print(f"Verified {len(rows)} recorded ranks, {len(legal)} stock-legal, none selected. "
          f"Rank {best['rank']} has minimum visibility difference {abs(best['visibility_delta']):.6f}. "
          f"Verified {source_count} pinned source blobs.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, help='Git checkout containing the pinned source commit')
    args = parser.parse_args()
    try:
        verify(args.repo)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(2, f'Archive verification failed: {error}\n')


if __name__ == '__main__':
    main()
