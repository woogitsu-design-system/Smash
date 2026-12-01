"""Evaluate the frozen, fixed-donor 104/9103 static preselection once."""

import ast
from collections import Counter
from dataclasses import replace
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'source/tools/gameplay'
sys.path[:0] = [str(SOURCE), str(SOURCE / 'gen')]

from alpine_lab import LEVELS, assess_layout, write_json
from geometry import distance, percentile, signature
from ground_target import level_sha256, ranked_positions
import layout_tool as layout
from relocate_target import moved_layers
from spread import nearest_if_novel


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((ROOT / name).read_bytes())


def pairs(items, targets):
    dependencies = set()
    for base in items:
        if base.supports:
            continue
        fallen = {base.item_id}
        for item in items:
            if item.supports and set(item.supports) <= fallen:
                fallen.add(item.item_id)
        dependencies |= {(base.item_id, target) for target in (fallen - {base.item_id}) & targets}
    return dependencies


def min_target_d2(x, z, others):
    return round(min((x - item.x) ** 2 + (z - item.z) ** 2 for item in others), 10)


def historical_thresholds(history):
    references = [(i, j, distance(history[i], history[j])) for i, j in itertools.combinations(range(60), 2)]
    return [percentile([d for i, j, d in references if j == i + 1], 0.2),
            percentile([d for i, j, d in references if i // 20 == j // 20], 0.05),
            percentile([d for _, _, d in references], 0.01)]


def run():
    need(not (ROOT / 'result.json').exists(), 'A static result already exists')
    freeze = ROOT / 'preselection.sha256'
    for line in freeze.read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        need(sha(ROOT / name) == digest, f'Frozen {name} differs')
    plan, gen, raw = (read(path) for path in ('preselection.json', 'input/generation.json', 'input/level_9103.json'))
    catalog = layout.load_products()
    assignment, = ast.parse((ROOT / 'input/chapter_03.py').read_text()).body
    recipes = ast.literal_eval(assignment.value)
    parsed = [layout.build_layout(spec['layers'], catalog) for spec in recipes]
    signatures = [signature(items, catalog) for items in parsed]
    history = [signature(layout.build_layout(spec['layers'], catalog), catalog)
               for spec in sorted(LEVELS, key=lambda spec: spec['id']) if 1 <= spec['id'] <= 80]
    thresholds = gen['thresholds']
    need(len(recipes) == 20 and len(history) == 80 and historical_thresholds(history) == thresholds,
         'Completed chapter or archived campaign thresholds differ')
    need(gen['seed'] == plan['seed'] and gen['grammar'] == plan['grammar'], 'Control generation provenance mismatch')
    slot = next(i for i, spec in enumerate(recipes) if spec['id'] == plan['level'])
    spec, entry, original_items = recipes[slot], gen['levels'][slot], parsed[slot]
    want = plan['expected_control']
    archived_row = next(row for row in read('input/archived-profiles.json')['rows']
                        if (row['seed'], row['level'], row['arm']) == (plan['seed'], plan['level'], 'spread'))
    log = (ROOT / 'input/profile.log').read_text()
    match = re.search(r'removed-after-shot=(\[[^\]]*\])', log)
    historical = read('input/result.json')
    need(raw == layout.to_level_json(spec, original_items, catalog)
         and level_sha256(spec, original_items, catalog) == archived_row['fixture_sha256']
         and sha(ROOT / 'input/level_9103.json') == archived_row['fixture_sha256']
         and sha(ROOT / 'input/profile.log') == archived_row['profile_log_sha256'], 'Raw or native archive provenance mismatch')
    need(match is not None and json.loads(match[1]) == archived_row['profile'] == historical['profile'] == want['profile']
         and historical['failed_filter'] == archived_row['failed_filter'] == want['failed_filter']
         and historical['long_settle_passed'] is True and entry['target'] == archived_row['target'] == want['target']
         and all(f'PASS level {plan["level"]} stability' in (ROOT / f'input/{name}').read_text()
                 for name in ('settle.log', 'settle20.log')), 'Prior F4 / profile eligibility mismatch')
    control_gate, _, targets, visibility = assess_layout(dict(spec, goal=spec['goal'].copy()), catalog)
    control_campaign = nearest_if_novel(signatures[slot], slot, signatures, history, *thresholds)
    need(control_gate == 0 and visibility == entry['visibility'] == want['minimum_visibility']
         and control_campaign == entry['nearest_campaign'] == want['nearest_campaign']
         and len(targets) == archived_row['supply'] == want['supply'] and want['q'] == min(len(targets) - 1, match and json.loads(match[1])[-1]),
         'Control failed to reconstruct static eligibility, supply or prior goal')
    need(entry['chapter_distances'] == [distance(signatures[slot], sig) for sig in signatures[:slot]],
         'Control chapter novelty distances differ')
    old_pairs = pairs(original_items, targets)
    remove_pair = tuple(plan['removed_dependency'])
    need(len(old_pairs) == 5 and remove_pair in old_pairs, 'Expected support edge absent')
    donor_index = next(i for i, item in enumerate(original_items) if item.item_id == plan['donor'])
    donor = original_items[donor_index]
    need(donor.item_id in targets and donor.supports and not any(donor.item_id in item.supports for item in original_items),
         'Fixed donated item is not an elevated counting leaf')
    others = [item for item in original_items if item.item_id in targets and item is not donor]
    old_d2 = min_target_d2(donor.x, donor.z, others)
    ranks = [point for point in ranked_positions(others) if point[2] > old_d2]
    ledger = []
    selected = None
    eligible_gate_ranks = []
    for rank, (x, z, d2) in enumerate(ranks[:plan['clearance_improving_rank_cap']], 1):
        row = dict(rank=rank, x_m=x, z_m=z, nearest_target_squared_m2=d2)
        ledger.append(row)
        moved = replace(donor, x=x, z=z)
        if layout.footprint_leaves_table(moved, original_items[:donor_index]):
            row['verdict'] = 'G1_footprint_precheck'
            continue
        trial = dict(spec, layers=moved_layers(spec['layers'], donor, donor_index, x, z), goal=spec['goal'].copy())
        gate, items, trial_targets, fraction = assess_layout(trial, catalog)
        row.update(visibility=fraction if gate != 1 else None, authored_supports=items[donor_index].supports)
        if gate:
            row['verdict'] = f'G{gate}'
            continue
        sig = signature(items, catalog)
        nearest = nearest_if_novel(sig, slot, signatures, history, *thresholds)
        row['nearest_campaign'] = nearest
        if nearest is None:
            row['verdict'] = 'G3'
            continue
        eligible_gate_ranks.append(rank)
        row['visibility_delta'] = fraction - visibility
        item = items[donor_index]
        if item.supports or abs(item.bottom - layout.PLATFORM_TOP_Y) > layout.EPS or any(item.item_id in x.supports for x in items):
            row['verdict'] = 'donor_not_grounded_leaf'
            continue
        level = layout.to_level_json(trial, items, catalog)
        position = level['products'][donor_index]['position']
        level['products'][donor_index]['position'] = raw['products'][donor_index]['position']
        if level != raw or trial_targets != targets:
            row['verdict'] = 'non_donor_or_goal_fields_changed'
            continue
        new_pairs = pairs(items, trial_targets)
        row.update(dependencies_removed=sorted(old_pairs - new_pairs), dependencies_added=sorted(new_pairs - old_pairs),
                   position_m=position)
        if new_pairs != old_pairs - {remove_pair}:
            row['verdict'] = 'dependency_delta'
            continue
        if abs(row['visibility_delta']) > plan['visibility_caliper_absolute']:
            row['verdict'] = 'visibility_caliper'
            continue
        row['verdict'] = 'selected'
        row['fixture_sha256'] = level_sha256(trial, items, catalog)
        level['products'][donor_index]['position'] = position
        write_json(ROOT / 'level_9103_selected.json', level)
        write_json(ROOT / 'recipe_selected.json', trial)
        need(sha(ROOT / 'level_9103_selected.json') == row['fixture_sha256'], 'Selected serialization differs')
        selected = row
        break
    result = dict(status='selected' if selected else 'no_eligible_placement', freeze_sha256=sha(freeze),
                  old_position_m=raw['products'][donor_index]['position'], old_clearance_squared_m2=old_d2,
                  old_dependencies=sorted(old_pairs), stock_thresholds=thresholds, clearance_improving_pool=len(ranks),
                  inspected=len(ledger), eligible_stock_gate_ranks=eligible_gate_ranks, selected=selected, records=ledger,
                  counts=Counter(row['verdict'] for row in ledger))
    write_json(ROOT / 'result.json', result)
    print(json.dumps({key: value for key, value in result.items() if key != 'records'}, indent=2))


if __name__ == '__main__':
    run()
