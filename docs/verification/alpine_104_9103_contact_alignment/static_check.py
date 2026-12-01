"""Check only the two frozen X offsets on the archived Alpine 104/9103 fixture."""

import ast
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
from ground_target import level_sha256
import layout_tool as layout
from relocate_target import moved_layers
from spread import nearest_if_novel


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((ROOT / name).read_bytes())


def support_map(items):
    return {i.item_id: i.supports for i in items}


def main():
    needs_fresh_result = not (ROOT / 'static-result.json').exists()
    need(needs_fresh_result, 'Static results already exist')
    freeze = ROOT / 'freeze.sha256'
    for line in freeze.read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        need(sha(ROOT / name) == digest, f'Frozen {name} changed')
    plan, gen, neutral = (read(name) for name in ('plan.json', 'input/generation.json', 'input/level_9103.json'))
    historical = read('input/result.json')
    log = (ROOT / 'input/profile.log').read_text()
    profile = re.search(r'removed-after-shot=(\[[^\]]*\])', log)
    need(profile is not None and json.loads(profile[1]) == historical['profile'] == plan['prior_profile']
         and historical['long_settle_passed'] is True and historical['failed_filter'] == plan['prior_gate']
         and all(f'PASS level {plan["level"]} stability' in (ROOT / f'input/{name}').read_text()
                 for name in ('settle.log', 'settle20.log')), 'Archive profile or F4 mismatch')
    assignment, = ast.parse((ROOT / 'input/chapter_03.py').read_text()).body
    recipes = ast.literal_eval(assignment.value)
    catalog = layout.load_products()
    layout_items = [layout.build_layout(spec['layers'], catalog) for spec in recipes]
    signatures = [signature(items, catalog) for items in layout_items]
    history = [signature(layout.build_layout(spec['layers'], catalog), catalog)
               for spec in sorted(LEVELS, key=lambda spec: spec['id']) if 1 <= spec['id'] <= 80]
    distances = [(i, j, distance(history[i], history[j])) for i, j in itertools.combinations(range(60), 2)]
    thresholds = [percentile([d for i, j, d in distances if j == i + 1], 0.2),
                  percentile([d for i, j, d in distances if i // 20 == j // 20], 0.05),
                  percentile([d for _, _, d in distances], 0.01)]
    need(len(recipes) == 20 and len(history) == 80 and thresholds == gen['thresholds'], 'Archived stock novelty context differs')
    slot = next(i for i, spec in enumerate(recipes) if spec['id'] == plan['level'])
    spec, entry, items = recipes[slot], gen['levels'][slot], layout_items[slot]
    need(neutral == layout.to_level_json(spec, items, catalog)
         and level_sha256(spec, items, catalog) == sha(ROOT / 'input/level_9103.json'), 'Neutral recipe does not rebuild byte-for-byte')
    need(gen['seed'] == plan['seed'] and gen['grammar'] == 'spread' and entry['target'] == plan['prior_target_depth'],
         'Archive generation controls differ')
    gate, _, targets, visibility = assess_layout(dict(spec, goal=spec['goal'].copy()), catalog)
    nearest = nearest_if_novel(signatures[slot], slot, signatures, history, *thresholds)
    need(gate == 0 and nearest is not None and nearest == entry['nearest_campaign'] and visibility == entry['visibility']
         and entry['chapter_distances'] == [distance(signatures[slot], other) for other in signatures[:slot]],
         'Neutral stock eligibility differs')
    ordinary = plan['ordinary']
    need(len(targets) == ordinary['counting_supply'] and neutral['goal']['required'] == ordinary['required']
         and neutral['base_shots'] == ordinary['base_shots']
         and neutral['stars']['three_star_max_shots'] == ordinary['three_star_cap'], 'Neutral ordinary controls differ')
    old_supports = support_map(items)
    slot_donor = next(i for i, item in enumerate(items) if item.item_id == plan['donor'])
    donor = items[slot_donor]
    need(donor.supports == [plan['direct_support']] and donor.item_id in targets
         and all(donor.item_id not in ls for ls in old_supports.values())
         and neutral['products'][slot_donor]['position'] == plan['positions_m']['neutral'], 'Neutral donor placement differs')
    records = {'neutral': dict(position_m=plan['positions_m']['neutral'], gate_1_2=gate, gate_3=True,
                               visibility=visibility, nearest_campaign=nearest,
                               fixture_sha256=sha(ROOT / 'input/level_9103.json'), eligible=True)}
    accepted = {}
    for arm in plan['arm_order'][1:]:
        expected = plan['positions_m'][arm]
        trial = dict(spec, layers=moved_layers(spec['layers'], donor, slot_donor, expected[0], expected[2]), goal=spec['goal'].copy())
        trial_gate, trial_items, trial_targets, fraction = assess_layout(trial, catalog)
        sig = signature(trial_items, catalog)
        distances = {str(recipes[i]['id']): distance(sig, other) for i, other in enumerate(signatures) if i != slot}
        trial_campaign = nearest_if_novel(sig, slot, signatures, history, *thresholds)
        layer = layout.to_level_json(trial, trial_items, catalog)
        product = layer['products'][slot_donor]
        actual = product['position'].copy()
        product['position'][0] = neutral['products'][slot_donor]['position'][0]
        same = layer == neutral
        product['position'] = actual
        trial_supports = support_map(trial_items)
        same_supports = trial_supports == old_supports
        matches_visibility = abs(fraction - visibility) <= plan['visibility_caliper_absolute']
        eligible = trial_gate == 0 and trial_campaign is not None and same and same_supports and matches_visibility \
            and targets == trial_targets and actual == expected
        records[arm] = dict(position_m=actual, expected_position_m=expected, gate_1_2=trial_gate,
                            gate_3=trial_campaign is not None, visibility=fraction, visibility_delta=fraction - visibility,
                            nearest_campaign=trial_campaign, chapter_distances=distances, matches_visibility=matches_visibility,
                            same_support_graph=same_supports, support_changes={i: [old_supports.get(i), trial_supports.get(i)]
                                for i in old_supports.keys() | trial_supports.keys() if old_supports.get(i) != trial_supports.get(i)},
                            same_other_fields=same, same_targets=trial_targets == targets, eligible=eligible,
                            fixture_sha256=level_sha256(trial, trial_items, catalog))
        if eligible:
            accepted[arm] = (layer, trial)
    both = set(accepted) == set(plan['arm_order'][1:])
    if both:
        for arm, (level, recipe) in accepted.items():
            write_json(ROOT / f'level_9103_{arm}.json', level)
            write_json(ROOT / f'recipe_{arm}.json', recipe)
            need(sha(ROOT / f'level_9103_{arm}.json') == records[arm]['fixture_sha256'], f'{arm} serialized bytes differ')
    result = dict(status='both_eligible' if both else 'static_gate_stop', freeze_sha256=sha(freeze),
                  stock_thresholds=thresholds, target_ids=sorted(targets), original_supports=old_supports,
                  arms=records, fixture_outputs_emitted=both)
    write_json(ROOT / 'static-result.json', result)
    print(json.dumps({arm: {k: v for k, v in record.items() if k != 'chapter_distances'}
                      for arm, record in records.items()}, indent=2))


if __name__ == '__main__':
    main()
