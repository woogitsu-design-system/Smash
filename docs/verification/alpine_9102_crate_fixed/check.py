"""Recompute the archived p14 static choice with the stock generator."""
import argparse
from copy import deepcopy
from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path
import runpy
import subprocess
import sys


HERE = Path(__file__).resolve().parent


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(spec, items, catalog, layout):
    level = layout.to_level_json(spec, items, catalog)
    return (json.dumps(level, ensure_ascii=False, indent=1) + "\n").encode()


def require(condition, label):
    if not condition:
        raise ValueError(label)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=HERE.parents[2])
    repo = parser.parse_args().repo.resolve()
    plan_bytes = (HERE / "static-plan.json").read_bytes()
    plan = json.loads(plan_bytes)
    subprocess.run(["git", "-C", str(repo), "diff", "--exit-code", plan["source_revision"], "HEAD",
                    "--", ".", ":!docs"], check=True)
    subprocess.run(["git", "-C", str(repo), "diff", "--quiet", "HEAD", "--", ".", ":!docs"], check=True)

    sys.path[:0] = [str(repo / "tools/gameplay/gen"), str(repo / "tools/gameplay")]
    import alpine_lab as lab
    from geometry import visibility
    import layout_tool as layout

    docs = repo / "docs" / "verification"
    raw = (docs / "alpine_9102_column_offset" / "seed_41_level_9102_minus.json").read_bytes()
    recipe = docs / "alpine_9102_offset_downstream" / "chapter_03.py"
    require(sha(raw) == plan["control_fixture_sha256"] and sha(recipe.read_bytes()) == plan["control_recipe_sha256"],
            "Frozen input changed")
    stock = json.loads(raw)
    base_spec = runpy.run_path(str(recipe))["LEVELS"][0]
    catalog = layout.load_products()
    baseline_gate, baseline_items, baseline_targets, baseline_visibility = lab.assess_layout(deepcopy(base_spec), catalog)
    require(baseline_gate == 0 and encode(base_spec, baseline_items, catalog, layout) == raw,
            "Frozen control cannot be rebuilt")
    original_index = next(i for i, item in enumerate(baseline_items) if item.item_id == plan["item"])
    original_item = baseline_items[original_index]
    require(original_item.product_id == plan["product"] and original_item.supports == [],
            "Unexpected stock crate")
    layers = base_spec["layers"]
    old_token = "wood_crate_small@-0.180,0.55"
    require(sum(layer.split().count(old_token) for layer in layers) == 1, "Frozen crate token not unique")

    records, selected = [], None
    for x_text in plan["candidate_x_m"]:
        if selected is not None:
            records.append({"x_m": x_text, "status": "unreached_after_selection"})
            continue
        trial = deepcopy(base_spec)
        z_text = plan["candidate_z_m"]
        token = f"{plan['product']}@{x_text},{z_text}"
        trial["layers"] = [layer.replace(old_token, token) if old_token in layer.split() else layer for layer in layers]
        gate, items, targets, fraction = lab.assess_layout(trial, catalog)
        shifted = items[original_index]
        corner = math.hypot(abs(shifted.x) + shifted.half[0], abs(shifted.z) + shifted.half[2])
        supports = all(a.supports == b.supports for a, b in zip(baseline_items, items, strict=True))
        overlaps = [i.item_id for i in items if i is not shifted and layout._footprint_overlap(shifted, i) is not None]
        placement = all(a == b for a, b in zip(baseline_items, items, strict=True) if a.item_id != plan["item"])
        require(shifted.x == float(x_text) and shifted.z == float(z_text), "Unexpected candidate placement")

        emitted = encode(trial, items, catalog, layout)
        expected = deepcopy(stock)
        expected["products"][original_index]["position"][0] = float(Decimal(x_text))
        expected["products"][original_index]["position"][2] = float(Decimal(z_text))
        only_position = json.loads(emitted) == expected
        passes = (gate == 0 and targets == baseline_targets and not overlaps and placement and only_position
                  and supports and corner <= layout.PLATFORM_RADIUS)
        row = {
            "x_m": x_text, "z_m": z_text, "status": "selected" if passes else "rejected",
            "canonical_gate": gate, "minimum_visibility": fraction,
            "p02_visibility": visibility(items, {"p02"}),
            "deck_corner_radius_m": corner, "deck_corner_pass": corner <= layout.PLATFORM_RADIUS,
            "same_support_graph": supports, "same_other_placements": placement, "overlap_ids": overlaps,
            "only_crate_raw_xz_changed": only_position, "raw_sha256": sha(emitted),
        }
        records.append(row)
        if passes:
            selected = row
            require(emitted == (HERE / "seed_41_level_9102_crate.json").read_bytes(),
                    "Selected fixture bytes disagree")
            require(trial == json.loads((HERE / "recipe.json").read_bytes()),
                    "Selected recipe disagrees")

    result = {"plan_sha256": sha(plan_bytes), "control_visibility": baseline_visibility,
              "records": records, "selection": selected}
    require(selected is not None and result == json.loads((HERE / "selection.json").read_bytes()),
            "Static selection receipt disagrees")
    print(f"Static selection verified: {selected['x_m']}, {selected['z_m']} m; fixture {selected['raw_sha256']}")



if __name__ == "__main__":
    main()
