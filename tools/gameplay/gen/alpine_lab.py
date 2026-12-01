#!/usr/bin/env python3
"""Generate a seed-reproducible Alpine lab chapter and optionally measure filters 4–8."""

import argparse
import itertools
import json
import pprint
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import layout_tool as layout
from level_recipes import LEVELS
from geometry import distance, percentile, signature, visibility


LAB_IDS = range(9100, 9120)
TARGET_DEPTHS = (3, 4, 4, 5, 4, 5, 5, 6, 5, 7, 4, 5, 6, 5, 6, 6, 5, 7, 6, 8)
MIN_PIECES, MAX_PIECES = 22, 40


def shot_schedule(target):
    return round(1.35 * target + 5.4), [target + 1, target + 4]


def cap_shot_metadata(cap_shots):
    if cap_shots is None:
        return None
    uid, shots = cap_shots
    if type(uid) is not int or uid not in LAB_IDS:
        raise ValueError(f"--cap-shots requires a lab ID in {LAB_IDS.start}–{LAB_IDS.stop - 1}")
    original, (_, two_star) = shot_schedule(TARGET_DEPTHS[LAB_IDS.index(uid)])
    if type(shots) is not int or not two_star <= shots < original:
        raise ValueError(f"--cap-shots for level {uid} requires an integer from {two_star} to {original - 1}")
    return dict(id=uid, original=original, shots=shots)


def candidate(rng, slot, seed, attempt):
    # Independently supported towers, a shared lintel or a single raised deck.
    base = rng.choice(["masts", "gate", "deck", "steps", "pyramid"])
    n = rng.choice([2, 3, 4]) if base != "deck" else 2
    span = rng.uniform(0.45, 0.64)
    xs = [-span + 2 * span * i / (n - 1) for i in range(n)]
    z = rng.choice([-0.24, -0.1, 0.04])
    tiers = rng.randint(2, 5)
    layers = []

    def row(points, choices, depth=z):
        return " ".join(f"{rng.choice(choices)}@{x:.3f},{depth:.2f}" for x in points)

    goods = [
        "jam_red",
        "jam_orange",
        "milk_carton",
        "cookie_box",
        "ice_cube",
        "ice_pillar",
        "soda_blue",
        "apple_can",
        "juice_carton",
        "cola_glass",
    ]
    theme = rng.choice(
        [
            ["ice_cube", "ice_pillar"],
            ["jam_red", "jam_orange", "cola_glass"],
            ["milk_carton", "cookie_box", "juice_carton"],
            ["apple_can", "soda_blue"],
            goods,
        ]
    )
    goods = theme * 6 + goods
    if base == "deck":
        xs = [-0.4, 0.4]
        layers.append(row(xs, ["ice_slab"]))
    elif base == "gate":
        layers += [row(xs, ["ice_cube"]), row([0], ["ice_beam"])]
    for tier in range(tiers):
        points = xs
        if base == "steps":
            points = xs[min(tier // 2, n - 1) :]
        elif base == "pyramid" and tier > 0:
            points = xs[1:-1] or xs[:1]
        layers.append(row(points, goods))
    corners = rng.sample([-0.67, -0.18, 0.23, 0.66], rng.randint(1, 3))
    layers.append(
        row(corners, ["wood_crate_small", "jam_red", "apple_can", "ice_cube"], 0.55)
    )
    # Second rank of luggage makes Alpine's substantial 22–39 piece towers.
    # Non-counting freight can shelter targets, and still occludes them in filter 2.
    back = rng.choice([[-0.50, 0, 0.50], [-0.60, -0.20, 0.20, 0.60]])
    back_z = rng.choice([-0.45, -0.56, -0.67])
    freight = rng.choice([True, False])
    for _ in range(rng.randint(2, 5)):
        tokens = row(back, goods, back_z).split()
        layers.append(" ".join(t + "!" if freight else t for t in tokens))
    goal_type = ["remove_count", "remove_percent", "break_ice", "remove_tagged"][
        slot % 4
    ]
    goal = {"type": goal_type, "required": 2}
    if goal_type == "remove_percent":
        goal["percent"] = 75
    if goal_type == "remove_tagged":
        goal["product_ids"] = ["soda_blue", "apple_can", "jam_red", "jam_orange"]
    target = TARGET_DEPTHS[slot]
    shots, stars = shot_schedule(target)
    return (
        base,
        target,
        dict(
            id=LAB_IDS[slot],
            world="alpine",
            title=f"Alpine lab {slot+1:02d}",
            design=f"M0 seed={seed}, slot={slot+1}, draw={attempt}, base={base}, tiers={tiers}, target={target}",
            layers=layers,
            goal=goal,
            shots=shots,
            stars=stars,
        ),
    )


def write_json(path, value):
    path.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n")


def assess_layout(spec, catalog, *, skip_placement_after_warning=False):
    items = layout.build_layout(
        spec["layers"], catalog, skip_placement_after_warning=skip_placement_after_warning
    )
    targets = {
        i.item_id for i in items if layout.counting_items(spec, [i], catalog)
    }
    if spec["goal"]["type"] != "remove_percent":
        spec["goal"]["required"] = max(2, len(targets) - 1)
    required = layout.resolve_required(spec, items, catalog)
    wood = sum(catalog[i.product_id]["material"] == "wood" for i in items)
    if (
        layout.validate_spec(spec, items, catalog)
        or not MIN_PIECES <= len(items) <= MAX_PIECES
        or wood > 0.2 * len(items)
        or len(targets) <= required
        or max(i.top for i in items) > 4.1
    ):
        return 1, items, targets, 0.0
    fraction = visibility(items, targets)
    if fraction < 0.3:
        return 2, items, targets, fraction
    return 0, items, targets, fraction


def validate_target(name, target, grammar):
    if target not in LAB_IDS:
        raise ValueError(f"{name} must be a lab ID in {LAB_IDS.start}–{LAB_IDS.stop - 1}")
    if grammar != "spread":
        raise ValueError(f"{name} requires --grammar spread")


def validate_relocation_budget(budget, target, *, resume=False):
    if budget is None:
        return
    if type(budget) is not int or budget < 1:
        raise ValueError("--relocation-budget must be a positive integer")
    if target is None and not resume:
        raise ValueError("--relocation-budget requires --relocate-target")


def validate_shift_request(selection, grammar):
    if selection is None:
        return None
    from shift_target_x import shift_request

    request = shift_request(selection)
    validate_target("--shift-target-x", request["id"], grammar)
    return request


def generate(seed, out, grammar="v0", ground_target=None, relocate_target=None, *, relocation_budget=None,
             cap_shots=None, shift_target_x=None):
    if ground_target is not None and relocate_target is not None:
        raise ValueError("--ground-target and --relocate-target are mutually exclusive")
    shift = validate_shift_request(shift_target_x, grammar)
    if shift is not None and (ground_target is not None or relocate_target is not None):
        raise ValueError("--shift-target-x cannot be combined with another geometry amendment")
    validate_relocation_budget(relocation_budget, relocate_target)
    shot_cap = cap_shot_metadata(cap_shots)
    for name, target in (("--ground-target", ground_target), ("--relocate-target", relocate_target)):
        if target is not None:
            validate_target(name, target, grammar)
    catalog = layout.load_products()
    history = [
        signature(layout.build_layout(s["layers"], catalog), catalog)
        for s in sorted(LEVELS, key=lambda spec: spec["id"])
        if 1 <= s["id"] <= 80
    ]
    pairs = [
        (i, j, distance(history[i], history[j]))
        for i, j in itertools.combinations(range(60), 2)
    ]
    recent, chapter, global_min = (
        percentile([d for i, j, d in pairs if j == i + 1], 0.2),
        percentile([d for i, j, d in pairs if i // 20 == j // 20], 0.05),
        percentile([d for i, j, d in pairs], 0.01),
    )
    rng = random.Random(seed)
    signatures, bases, recipes, entries = [], [], [], []
    dropped = [0] * 3
    for slot in range(len(LAB_IDS)):
        for attempt in range(1, 10001):
            base, target, spec = candidate(rng, slot, seed, attempt)
            # Each generated recipe token produces one item in build_layout.
            piece_count = sum(len(layer.split()) for layer in spec["layers"])
            if not MIN_PIECES <= piece_count <= MAX_PIECES:
                dropped[0] += 1
                continue
            gate, items, targets, fraction = assess_layout(spec, catalog, skip_placement_after_warning=True)
            if gate:
                dropped[gate - 1] += 1
                continue
            sig = signature(items, catalog)
            ds = [distance(sig, s) for s in signatures]
            if (
                min(ds, default=1) < max(chapter, global_min)
                or min(ds[-5:], default=1) < recent
                or bases[-4:].count(base) >= 2
            ):
                dropped[2] += 1
                continue
            past = [distance(sig, s) for s in history]
            if min(past) < global_min:
                dropped[2] += 1
                continue
            signatures.append(sig)
            bases.append(base)
            recipes.append(spec)
            entries.append(
                dict(
                    id=spec["id"],
                    target=target,
                    draw=attempt,
                    visibility=fraction,
                    nearest_campaign=min(past),
                    chapter_distances=ds,
                )
            )
            write_json(
                out / layout.level_file_name(spec["id"]),
                layout.to_level_json(spec, items, catalog),
            )
            break
        else:
            raise RuntimeError(f"slot {slot+1} exhausted 10000 draws")
    mutation_report = None
    target_report = None
    target_key = None
    if grammar == "spread":
        from spread import spread_goals

        mutation_report = spread_goals(
            seed, recipes, entries, signatures, history, catalog, assess_layout,
            recent, chapter, global_min,
        )
        if ground_target is not None or relocate_target is not None or shift is not None:
            amend_args = (
                recipes, entries, mutation_report, signatures, history, catalog,
                assess_layout, (recent, chapter, global_min),
            )
            if ground_target is not None:
                from ground_target import add_ground_target

                target_key = "ground_target"
                target_report = add_ground_target(
                    LAB_IDS.index(ground_target), *amend_args, footprint_precheck=True,
                )
            elif relocate_target is not None:
                from relocate_target import relocate_target as apply_relocation

                target_key = "relocate_target"
                target_report = apply_relocation(
                    LAB_IDS.index(relocate_target), *amend_args, budget=relocation_budget,
                )
            else:
                from shift_target_x import shift_target_x as apply_shift

                target_key = "shift_target_x"
                target_report = apply_shift(LAB_IDS.index(shift["id"]), *amend_args, request=shift)
        for spec, change in zip(recipes, mutation_report):
            if change["accepted"]:
                items = layout.build_layout(spec["layers"], catalog)
                write_json(out / layout.level_file_name(spec["id"]),
                           layout.to_level_json(spec, items, catalog))
    if shot_cap is not None:
        spec = recipes[LAB_IDS.index(shot_cap["id"])]
        spec["shots"] = shot_cap["shots"]
        items = layout.build_layout(spec["layers"], catalog)
        write_json(out / layout.level_file_name(spec["id"]), layout.to_level_json(spec, items, catalog))
    (out / "chapter_03.py").write_text(
        "LEVELS = " + pprint.pformat(recipes, sort_dicts=False, width=105) + "\n"
    )
    metadata = dict(seed=seed, thresholds=[recent, chapter, global_min],
                    rejected=dropped, levels=entries)
    if mutation_report is not None:
        metadata.update(grammar=grammar, mutations=mutation_report)
    if target_report is not None:
        metadata[target_key] = target_report
    if shot_cap is not None:
        metadata["cap_shots"] = shot_cap
    write_json(out / "generation.json", metadata)
    return entries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=41)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--grammar", choices=["v0", "spread"], help="default: v0")
    amendment = parser.add_mutually_exclusive_group()
    amendment.add_argument("--ground-target", type=int, help="try one extra counting item on this spread lab ID")
    amendment.add_argument("--relocate-target", type=int, metavar="ID",
                           help="move one existing counting target to an isolated deck position "
                                "on this spread lab ID; resume inherits the saved amendment")
    amendment.add_argument("--shift-target-x", nargs=3, metavar=("ID", "ITEM", "OFFSET_MM"),
                           help="try a signed X offset in 0.1 mm increments for one counted deck leaf")
    parser.add_argument("--relocation-budget", type=int, metavar="N",
                        help="try at most N ranked proposals for --relocate-target; "
                             "resume inherits the saved budget")
    parser.add_argument("--cap-shots", type=int, nargs=2, metavar=("ID", "N"),
                        help="reduce the base ammunition of one lab board while preserving its star limits")
    parser.add_argument("--benchmark", action="store_true")
    parser.add_argument("--random-play", action="store_true",
                        help="measure random-play difficulty after a benchmark pass")
    parser.add_argument("--random-play-holdout", action="store_true",
                        help="measure random-play difficulty and confirm passes on a second seed block")
    parser.add_argument("--sandbox", help="use a named benchmark import cache")
    parser.add_argument(
        "--resume", action="store_true", help="continue a matching benchmark output"
    )
    parser.add_argument(
        "--stage-timeout", type=int, default=1200, help="wall seconds per Godot stage"
    )
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--limit", type=int, choices=range(1, 21), default=20)
    selection.add_argument("--level", type=int, choices=range(9100, 9120), metavar="ID",
                           help="benchmark one lab level (9100–9119)")
    args = parser.parse_args()
    try:
        validate_relocation_budget(args.relocation_budget, args.relocate_target, resume=args.resume)
        if args.shift_target_x is not None:
            uid, item, offset = args.shift_target_x
            args.shift_target_x = (int(uid), item, offset)
            validate_shift_request(args.shift_target_x, args.grammar or ("spread" if args.resume else "v0"))
            if args.relocation_budget is not None:
                raise ValueError("--shift-target-x cannot be combined with --relocation-budget")
        cap_shot_metadata(args.cap_shots)
        for name, target in (("--ground-target", args.ground_target), ("--relocate-target", args.relocate_target)):
            if target is not None:
                validate_target(name, target, args.grammar or ("spread" if args.resume else "v0"))
    except ValueError as exc:
        parser.error(str(exc))
    out = args.out.resolve()
    root = Path(layout.REPO).resolve()
    if root == out or root in out.parents or out in root.parents:
        parser.error("--out must be outside the checkout")
    if args.stage_timeout <= 0:
        parser.error("--stage-timeout must be positive")
    if args.level is not None and not args.benchmark:
        parser.error("--level requires --benchmark")
    if args.random_play and not args.benchmark:
        parser.error("--random-play requires --benchmark")
    if args.random_play_holdout and not args.benchmark:
        parser.error("--random-play-holdout requires --benchmark")
    if args.benchmark:
        from benchmark import benchmark_output, sandbox_path

        try:
            box = sandbox_path(args.sandbox)
            with benchmark_output(out, box):
                run(args, parser, out, box)
        except ValueError as exc:
            parser.error(str(exc))
    else:
        if args.sandbox is not None:
            parser.error("--sandbox requires --benchmark")
        out.mkdir(parents=True, exist_ok=True)
        run(args, parser, out, None)


def run(args, parser, out, box):
    shift_selection = getattr(args, "shift_target_x", None)
    if args.resume:
        if not args.benchmark or not (out / "run.json").is_file():
            parser.error("--resume requires --benchmark and an existing run.json")
        generation = json.loads((out / "generation.json").read_text())
        if generation["seed"] != args.seed:
            parser.error("--seed differs from the existing benchmark")
        if args.grammar and args.grammar != generation.get("grammar", "v0"):
            parser.error("--grammar differs from the existing benchmark")
        for key in ("ground_target", "relocate_target"):
            requested = getattr(args, key)
            if requested is not None and requested != generation.get(key, {}).get("id"):
                parser.error(f"--{key.replace('_', '-')} differs from the existing benchmark")
        if shift_selection is not None:
            requested = validate_shift_request(shift_selection, args.grammar or "spread")
            saved = generation.get("shift_target_x", {})
            if any(saved.get(key) != value for key, value in requested.items()):
                parser.error("--shift-target-x differs from the existing benchmark")
        saved_budget = generation.get("relocate_target", {}).get("budget")
        if args.relocation_budget is not None and args.relocation_budget != saved_budget:
            parser.error("--relocation-budget differs from the existing benchmark")
        if args.cap_shots is not None and cap_shot_metadata(args.cap_shots) != generation.get("cap_shots"):
            parser.error("--cap-shots differs from the existing benchmark")
        entries = generation["levels"]
    else:
        if any(out.iterdir()):
            parser.error("--out must be empty for a new run")
        entries = generate(
            args.seed, out, args.grammar or "v0", args.ground_target, args.relocate_target,
            relocation_budget=args.relocation_budget, cap_shots=args.cap_shots, shift_target_x=shift_selection,
        )
        print(f"Generated {len(entries)} lab levels in {out}", flush=True)
    if args.benchmark:
        from benchmark import run_benchmark

        if args.level is None:
            selected = entries[:args.limit]
        else:
            selected = [entry for entry in entries if entry["id"] == args.level]
            if not selected:
                parser.error("--level is absent from this generation")
        run_benchmark(out, selected, args.stage_timeout, args.resume, box,
                      targeted=args.level is not None,
                      random_play=args.random_play or args.random_play_holdout,
                      random_play_holdout=args.random_play_holdout)


if __name__ == "__main__":
    main()
