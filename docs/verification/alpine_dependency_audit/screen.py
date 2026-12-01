"""Frozen, retrospective authored-support screen. No fixture generation or Godot."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import runpy
import statistics
import subprocess
import sys
from fractions import Fraction


HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent
WORK = AUDIT.parent
REPO = WORK / "Snack-smash"
DESIGN = AUDIT / "design/matched-evaluation.md"
INVENTORY = AUDIT / "inventory/inventory.json"
METRIC = AUDIT / "measure/measure.py"
LAYOUT = REPO / "tools/gameplay/layout_tool.py"
GEOMETRY = REPO / "tools/gameplay/gen/geometry.py"
CATALOG = REPO / "data/products.json"
DESIGN_SHA = "1112a9cfc09a177189fdb406acc362d7269d86243c866985a89cb402c43fdbde"
RULES = {
    "arms": {"relocate_target": "relocated", "ground_target": "ground", "depth_trial": "ground"},
    "pair_by": ["seed", "level", "target", "accepted mutation's exact spread fixture SHA"],
    "archive_scope": "Complete-profile fixtures in the frozen inventory; retain every excluded row and unmatched treatment.",
    "root": "Supportless unprotected authored body; all descendants can lose supports, including protected intermediates.",
    "score": "Maximum effective dependent target count divided by counting supply, excluding the root itself; first authored root breaks ties.",
    "geometry": "Exact decoded stock fixture; pair geometry distinct on platform and complete authored product rows.",
    "matching": {"equal_supply": True, "equal_objects": True, "equal_visible_targets": True,
                 "visible_threshold": 0.30, "max_mean_visibility_change": 0.05, "max_top_height_change_m": 0.10},
    "min_matched_pairs": 4,
    "min_distinct_seeds": 3,
    "opening_direction": "Higher dependency score and higher mean visibility each predict higher R(1)/N.",
    "advance": "Sufficient primary pairs, dependency concordance above discordance, and at least one concordant pair with opposed or tied visibility.",
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def identity(path):
    return path.relative_to(WORK).as_posix()


def emit(path, value):
    with path.open("x") as file:
        json.dump(value, file, indent=2, sort_keys=True, allow_nan=False)
        file.write("\n")


def freeze():
    inventory = read(INVENTORY)
    need(digest(DESIGN) == DESIGN_SHA, "Frozen design differs")
    inputs = {identity(p): digest(p) for p in (DESIGN, INVENTORY, METRIC, LAYOUT, GEOMETRY, CATALOG, Path(__file__).resolve())}
    for row in inventory["rows"]:
        for record in row.get("inputs", {}).values():
            name, expected = record["path"], record["sha256"]
            need(name not in inputs or inputs[name] == expected, f"Conflicting archived pin: {name}")
            need(digest(WORK / name) == expected, f"Archived pin differs: {name}")
            inputs[name] = expected
    return {"rules": RULES, "inputs": inputs,
            "source_revision": subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()}


def build_static(row, layout, metric, visible, products):
    inputs = row["inputs"]
    fixture = read(WORK / inputs["raw"]["path"])
    level = row["level"]
    recipe = metric["read_recipe"]((WORK / inputs["recipe"]["path"]).read_bytes(), level)
    items = layout["build_layout"](recipe["layers"], products)
    canonical = metric["canonical"]
    need(canonical(layout["to_level_json"](recipe, items, products)) == canonical(fixture), "Fixture rebuild differs")
    targets = [i.item_id for i in items if layout["counting_items"](recipe, [i], products)]
    supply = len(targets)
    need(supply == row["supply"] and supply > 0, "Stock counting supply differs")
    supports = {i.item_id: i.supports for i in items}
    pairs = metric["dependency_pairs"](supports, targets)
    by_root = {i.item_id: [] for i in items if not i.supports and not i.protected}
    for root, target in pairs:
        if root in by_root:
            by_root[root].append(target)
    distribution = [{"root": root, "root_counts": root in targets, "dependent_ids": children,
                     "dependent_count": len(children), "share": len(children) / supply} for root, children in by_root.items()]
    winner = max(distribution, key=lambda x: x["dependent_count"], default=None)
    per_target = {target: visible(items, {target}) for target in targets}
    geometry_key = hashlib.sha256(canonical({key: fixture[key] for key in ("platform", "products")}).encode()).hexdigest()
    return {"geometry_sha256": geometry_key, "supply": supply, "effective_target_ids": targets,
            "goal_type": recipe["goal"]["type"], "objects": len(items), "max_top_m": max(i.top for i in items),
            "visible_targets": sum(v >= RULES["matching"]["visible_threshold"] for v in per_target.values()),
            "mean_visibility": statistics.fmean(per_target.values()), "per_target_visibility": per_target,
            "max_dependency_count": winner["dependent_count"] if winner else 0,
            "max_dependency_share": winner["share"] if winner else 0.0, "selected_root": winner,
            "root_distribution": distribution}


def key_for(row):
    return row["seed"], row["level"], row["target"], row["inputs"]["raw"]["sha256"]


def treatments(row):
    generation = read(WORK / row["inputs"]["generation"]["path"])
    need(generation["seed"] == row["seed"], "Generation seed differs")
    entry, = [entry for entry in generation["levels"] if entry["id"] == row["level"]]
    need(entry["target"] == row["target"], "Generation target differs")
    for field, role in RULES["arms"].items():
        arm = generation.get(field)
        if arm is not None and arm["id"] == row["level"]:
            yield role, arm


def freeze_matches(rows):
    by_key, unavailable, candidates, paired, pairs = {}, [], [], set(), []
    layout, metric = runpy.run_path(str(LAYOUT)), runpy.run_path(str(METRIC))
    visible = runpy.run_path(str(GEOMETRY))["visibility"]
    products = layout["load_products"]()
    for row in rows:
        alias = {k: row[k] for k in ("seed", "level", "cohort", "arm", "status", "gate")}
        if row["status"] != "available":
            unavailable.append(alias | {"reason": row.get("issue", row["status"])})
            continue
        key = key_for(row)
        try:
            meta = list(treatments(row))
            if key not in by_key:
                by_key[key] = build_static(row, layout, metric, visible, products) | {"aliases": [], "inputs": row["inputs"]}
        except (ValueError, KeyError, TypeError, OSError) as exc:
            unavailable.append(alias | {"reason": str(exc)})
            continue
        by_key[key]["aliases"].append(alias)
        for role, arm in meta:
            candidates.append((key, role, arm, alias))
    for treatment, role, arm, alias in candidates:
        ordinary = (*treatment[:3], arm["spread_fixture_sha256"])
        candidate = {"role": role, "treatment": treatment, "ordinary": ordinary, "alias": alias}
        if not arm["accepted"] or ordinary == treatment:
            unavailable.append(candidate | {"reason": "static_fallback_or_identical"})
            continue
        need(arm["fixture_sha256"] == treatment[-1], "Accepted amendment digest differs")
        if ordinary not in by_key:
            unavailable.append(candidate | {"reason": "ordinary_missing_from_complete_inventory"})
            continue
        pair_key = tuple(sorted((ordinary, treatment)))
        if pair_key in paired:
            continue
        paired.add(pair_key)
        baseline, moved = by_key[ordinary], by_key[treatment]
        if baseline["geometry_sha256"] == moved["geometry_sha256"] or baseline["goal_type"] != moved["goal_type"]:
            unavailable.append(candidate | {"reason": "same_geometry_or_different_goal_type"})
            continue
        limits = RULES["matching"]
        controlled = {
            "equal_supply": baseline["supply"] == moved["supply"],
            "equal_objects": baseline["objects"] == moved["objects"],
            "equal_visible_targets": baseline["visible_targets"] == moved["visible_targets"],
            "matched_mean_visibility": abs(moved["mean_visibility"] - baseline["mean_visibility"])
            <= limits["max_mean_visibility_change"],
            "matched_top_height": abs(moved["max_top_m"] - baseline["max_top_m"]) <= limits["max_top_height_change_m"],
        }
        pairs.append(candidate | {"controls": controlled, "primary": role == "relocated" and all(controlled.values())})
    used = {tuple(p[member]) for p in pairs for member in ("ordinary", "treatment")}
    unmatched = [{"key": key, "reason": "no_geometry_distinct_measured_mutation_pair"} for key in sorted(by_key) if key not in used]
    fixtures = [{"key": key, **data} for key, data in sorted(by_key.items())]
    return {"fixtures": fixtures, "pairs": pairs, "unavailable": unavailable, "unmatched": unmatched}


def profile(row):
    inputs = row["inputs"]
    level = row["level"]
    for phase in ("settle_short", "settle_long"):
        log = (WORK / inputs[phase]["path"]).read_text()
        need(f"PASS level {level} stability" in log and f"FAIL level {level}" not in log,
             "Frozen F4 endpoint failed")
    logged = (WORK / inputs["profile_log"]["path"]).read_text()
    match, = re.findall(r"removed-after-shot=(\[[^]]*\])", logged)
    counts = json.loads(match)
    receipt = read(WORK / inputs["stock_receipt"]["path"])
    n, target = row["supply"], row["target"]
    need(counts == row["profile"] == receipt["profile"] and bool(counts) and len(counts) <= target + 1
         and counts == sorted(counts) and all(type(v) is int and 0 <= v <= n for v in counts), "Frozen profile differs")
    q = min(n - 1, counts[min(target, len(counts)) - 1])
    crossing = next(i for i, count in enumerate(counts, 1) if count >= q)
    need(q > 0 and q == row["q"] and crossing == row["crossing"], "Stock calibration differs")
    t_minus_two = target - 2
    r_t2, t2_source = None, "unobserved"
    if 1 <= t_minus_two <= len(counts):
        r_t2, t2_source = counts[t_minus_two - 1], "observed"
    elif t_minus_two > len(counts) and counts[-1] == n:
        r_t2, t2_source = n, "saturated"
    need(r_t2 == row["r_t2"] and t2_source == row["r_t2_provenance"], "Frozen T−2 disagrees")
    return {"profile": counts, "stock_gate": receipt["failed_filter"], "q": q, "r1": counts[0],
            "r1_over_n": counts[0] / n, "r1_over_q": counts[0] / q, "f5_margin": 0.65 * q - counts[0],
            "first_crossing": crossing, "crossing_minus_target": crossing - target,
            "r_t_minus_two": r_t2, "r_t_minus_two_provenance": t2_source,
            "r_t_minus_two_over_n": r_t2 / n if r_t2 is not None else None,
            "f6_early_margin_q_minus_r_t_minus_two": q - r_t2 if r_t2 is not None else None}


def sign(value):
    return (value > 0) - (value < 0)


def agreement(x, y):
    return "tied" if not x or not y else "concordant" if x == y else "discordant"


def join(static, rows):
    fixture_keys = {tuple(obj["key"]): obj for obj in static["fixtures"]}
    native = {}
    for row in rows:
        if row["status"] != "available" or key_for(row) not in fixture_keys:
            continue
        key = key_for(row)
        recorded = profile(row)
        need(key not in native or native[key] == recorded, "Exact fixture aliases disagree on native profile")
        native[key] = recorded
    results = []
    for pair in static["pairs"]:
        a, b = map(tuple, (pair["ordinary"], pair["treatment"]))
        left, right = fixture_keys[a], fixture_keys[b]
        x, y = native[a], native[b]
        dscore = Fraction(right["max_dependency_count"], right["supply"]) - Fraction(left["max_dependency_count"], left["supply"])
        dopening = Fraction(y["r1"], right["supply"]) - Fraction(x["r1"], left["supply"])
        dvis = right["mean_visibility"] - left["mean_visibility"]
        direction = {"dependency": sign(dscore), "opening": sign(dopening), "mean_visibility": sign(dvis)}
        diffs = {k: y[k] - x[k] for k in ("r1_over_q", "f5_margin", "crossing_minus_target",
                                           "r_t_minus_two_over_n", "f6_early_margin_q_minus_r_t_minus_two")
                 if x[k] is not None and y[k] is not None}
        results.append(pair | {"ordinary_profile": x, "treatment_profile": y,
                                "delta_treatment_minus_ordinary": diffs | {"dependency_score": float(dscore),
                                    "r1_over_n": float(dopening), "mean_visibility": dvis},
                                "directions": direction, "dependency_agreement": agreement(sign(dscore), sign(dopening)),
                                "visibility_agreement": agreement(sign(dvis), sign(dopening)),
                                "dependency_visibility_different_direction": sign(dscore) * sign(dvis) == -1})
    primary = [pair for pair in results if pair["primary"]]
    seeds = sorted({pair["ordinary"][0] for pair in primary})
    dep = Counter(pair["dependency_agreement"] for pair in primary)
    vis = Counter(pair["visibility_agreement"] for pair in primary)
    additional = [pair["ordinary"][0:3] for pair in primary if pair["dependency_agreement"] == "concordant"
                  and (pair["dependency_visibility_different_direction"] or pair["directions"]["mean_visibility"] == 0)]
    enough = len(primary) >= RULES["min_matched_pairs"] and len(seeds) >= RULES["min_distinct_seeds"]
    decision = ("inconclusive_insufficient_pairs" if not enough else
                "advance_to_prospective_comparison" if dep["concordant"] > dep["discordant"] and additional else
                "unable_to_distinguish_from_visibility_baseline")
    tallies = {name: {"pairs": sum(pair["role"] == name for pair in results)} for name in ("relocated", "ground")}
    for label, totals in (("dependency", dep), ("mean_visibility", vis)):
        tallies[label] = {name: totals[name] for name in ("concordant", "discordant", "tied")}
    return {"decision": decision, "primary_pairs": len(primary), "primary_seeds": seeds,
            "extra_support_beyond_visibility": additional, "tallies": tallies,
            "complete_fixtures": len(native), "pairs": results,
            "descriptive_f6": [{"key": key, **{k: row[k] for k in
                ("stock_gate", "r_t_minus_two_provenance", "r_t_minus_two_over_n", "f6_early_margin_q_minus_r_t_minus_two",
                 "first_crossing", "crossing_minus_target")}} for key, row in sorted(native.items())]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "match", "join"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--freeze", type=Path)
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--matches", type=Path)
    parser.add_argument("--matches-sha256")
    args = parser.parse_args()
    if args.stage == "freeze":
        emit(args.out, freeze())
    else:
        need(digest(args.freeze) == args.freeze_sha256, "Analysis freeze digest differs")
        pins = read(args.freeze)
        need(pins["rules"] == RULES, "Frozen matching definitions differ")
        for path, expected in pins["inputs"].items():
            need(digest(WORK / path) == expected, f"Frozen input differs: {path}")
        rows = read(INVENTORY)["rows"]
        if args.stage == "match":
            emit(args.out, {"freeze_sha256": args.freeze_sha256, **freeze_matches(rows)})
        else:
            need(digest(args.matches) == args.matches_sha256, "Static match freeze digest differs")
            matches = read(args.matches)
            need(matches["freeze_sha256"] == args.freeze_sha256, "Static matching used a different freeze")
            emit(args.out, {"freeze_sha256": args.freeze_sha256, "matches_sha256": args.matches_sha256,
                            **join(matches, rows)})


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, SyntaxError) as error:
        print(f"Support-dependency screen rejected: {error}", file=sys.stderr)
        raise SystemExit(2)
