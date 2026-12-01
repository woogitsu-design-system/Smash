#!/usr/bin/env python3
"""Validate and compare the archived 109/9105 F9 pair without Godot."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import struct
import subprocess
import tarfile


SOURCE = "a6cfd3d59a3749eea702c419d7437d1a8cc49f05"
UID = 9105
FIXTURES = {
    "ordinary": "4794323e93b7864e46380488112c2ab9d747d2249ed4d0effde98cc0d368233f",
    "relocated": "d88665a93a32bdfc0b1ff0454f8314b124b012707469d88f191fd0be51e55e24",
}
POSITIONS = {"ordinary": [0, 3.008, 0.04], "relocated": [0.5, 1.11, 0.7]}
CATEGORIES = ("win_by_6", "win_7_to_12", "loss")
MATCH_FIELDS = ("ordered_roster", "roster_size", "item", "offset", "selection", "exact_aim")
SEEDS = list(range(1, 21))


def load_tools(repo):
    path = "docs/verification/alpine_seed104_random_play/verify.py"
    filename = f"{SOURCE}:{path}"
    code = subprocess.check_output(["git", "-C", str(repo), "show", filename])
    cohort = {"__name__": "archived_verifier", "__file__": filename}
    exec(compile(code, filename, "exec"), cohort)
    # This Git revision publishes the verifier. Native data use its pinned measurement revision.
    native = cohort["git_module"](repo, "tools/gameplay/gen/random_play.py")
    pcg = cohort["git_module"](repo, "docs/verification/alpine_111_9105_random_play/rng-check.py")["Pcg32"]
    return cohort, native, pcg


def read_bundle(path, cohort):
    require, sha = cohort["require"], cohort["sha"]
    expected = {"catalog.json", *(f"{arm}/{name}" for arm in FIXTURES for name in cohort["CASE_FILES"])}
    names = expected | {"SHA256SUMS"}
    files = {}
    with tarfile.open(path, "r:*") as archive:
        for entry in archive:
            require(entry.isfile() and entry.name in names and entry.name not in files,
                    f"Unexpected archive member: {entry.name}")
            with archive.extractfile(entry) as stream:
                files[entry.name] = stream.read()
    require(set(files) == names, "Missing archive entries")
    manifest = files.pop("SHA256SUMS").decode().splitlines()
    expected_rows = {f"{sha(files[name])}  {name}" for name in expected}
    require(len(manifest) == len(expected_rows) and set(manifest) == expected_rows, "Invalid checksums or coverage")
    return files


def extract_plays(raw, pcg, require):
    """The native record order and draw roster types were already validated."""
    rng = {seed: pcg(seed) for seed in SEEDS}
    tape = {seed: [] for seed in SEEDS}
    outcomes = {}
    for line in raw.decode().splitlines():
        kind, _, payload = line.partition(" ")
        if kind == "F9_AIM":
            row = json.loads(payload)
            seed, roster = row["seed"], row["eligible_ids"]
            expected = (rng[seed].index(len(roster)), rng[seed].index(5))
            require(expected == (row["body_index"], row["offset_index"]),
                    f"Seed {seed}, shot {row['shot']}: wrong draws for logged roster")
            tape[seed].append({"roster": roster, "item": row["item_id"], "offset": row["offset"],
                               "aim_f32_be_hex": struct.pack(">fff", *row["aim"]).hex()})
        elif kind == "F9_SHOT":
            row = json.loads(payload)
            tape[row["seed"]][-1]["removed_after"] = row["removed_after"]
        elif kind == "F9_PLAY":
            ending = json.loads(payload)
            outcomes[ending["seed"]] = ending
    return {seed: (outcomes[seed], tape[seed]) for seed in SEEDS}


def read_arm(name, case, catalog, cohort, native, pcg, key):
    require, sha = cohort["require"], cohort["sha"]
    fixture_sha = sha(case["fixture.json"])
    require(fixture_sha == FIXTURES[name], "Wrong calibrated fixture")
    fixture = json.loads(case["fixture.json"])
    stock = json.loads(case["stock.json"])
    run = json.loads(case["run.json"])
    require(set(run) == {"engine", "fingerprint"} and run["engine"] == cohort["ENGINE"]
            and re.fullmatch(cohort["HEX"], run["fingerprint"]), "Invalid stock fingerprint")
    controls, roster = native["_controls"](fixture, catalog, UID, stock["required"], fixture_sha)
    require(fixture["goal"] == {"type": "remove_percent", "percent": 92, "required": 12}
            and tuple(controls[k] for k in ("objects", "counting_supply", "ammo", "three_star_cap", "two_star_cap"))
            == (25, 13, 12, 6, 9), "Wrong stock controls")
    cohort["verify_stability"](UID, case, stock, controls)
    replay = cohort["verified_replay"](UID, stock, json.loads(case["solve.json"]), case["replay.log"].decode(), controls)
    receipt, raw = json.loads(case["f9.json"]), case["native.log"]
    expected_key = dict(key, fixture_sha256=fixture_sha, stock_result_sha256=sha(case["stock.json"]),
                        benchmark_fingerprint=run)
    require(receipt["id"] == UID and type(receipt["native_exit"]) is int and receipt["native_exit"] == 0
            and "error" not in receipt and re.fullmatch(r"random-play-attempt-[a-zA-Z0-9_]+", receipt["attempt"])
            and receipt["key"] == expected_key and receipt["native_log_sha256"] == sha(raw), "Invalid F9 receipt")
    summary = native["_validate"](raw, controls, roster)
    require(all(type(receipt.get(k)) is type(v) and receipt[k] == v for k, v in summary.items()),
            "F9 receipt differs from native readback")
    return fixture, dict(summary, fixture_sha256=fixture_sha, stock_replay=replay), extract_plays(raw, pcg, require)


def play_metrics(play):
    ending, shots = play
    cumulative = [0, *(shot["removed_after"] for shot in shots)]
    gains = [right - left for left, right in zip(cumulative, cumulative[1:])]
    depth = len(shots)
    category = "loss" if not ending["won"] else "win_by_6" if depth <= 6 else "win_7_to_12"
    return {"category": category, "shots": depth, "depth_to_goal": depth if ending["won"] else None,
            "removed": ending["removed"], "stars": ending["stars"], "opening_gain": gains[0],
            "largest_gain": max(gains), "positive_shots": sum(gain > 0 for gain in gains), "gains": gains,
            "removed_after_6_still_at_risk": cumulative[6] if depth > 6 else None}


def shot_matches(a, b):
    return {"ordered_roster": a["roster"] == b["roster"], "roster_size": len(a["roster"]) == len(b["roster"]),
            "item": a["item"] == b["item"], "offset": a["offset"] == b["offset"],
            "selection": (a["item"], a["offset"]) == (b["item"], b["offset"]),
            "exact_aim": a["aim_f32_be_hex"] == b["aim_f32_be_hex"]}


def summarize_matches(rows):
    matches = Counter(key for row in rows for key, same in row.items() if same)
    return {"shared_shots": len(rows), "matches": {key: matches[key] for key in MATCH_FIELDS}}


def compare(path, repo):
    cohort, native, pcg = load_tools(repo)
    require, sha = cohort["require"], cohort["sha"]
    files = read_bundle(path, cohort)
    catalog = files["catalog.json"]
    require(catalog == cohort["git_blob"](repo, "data/products.json"), "Catalog differs from pinned source")
    key = {"catalog_sha256": sha(catalog), "engine_sha256": cohort["ENGINE_SHA"], "seeds": SEEDS,
           "driver_sha256": sha(cohort["git_blob"](repo, "tools/gameplay/gen/random_play.gd"))}
    arms, fixtures, plays = {}, {}, {}
    for name in FIXTURES:
        case = {file: files[f"{name}/{file}"] for file in cohort["CASE_FILES"]}
        try:
            fixtures[name], arms[name], plays[name] = read_arm(name, case, json.loads(catalog), cohort, native, pcg, key)
            item = next(row for row in fixtures[name]["products"] if row["id"] == "p07")
            require(item["position"] == POSITIONS[name] and item["counts_for_goal"] is True
                    and item["product_id"] == "cola_glass", "Wrong predeclared relocation")
            item["position"] = POSITIONS["ordinary"]
        except (ValueError, KeyError, TypeError, RuntimeError, OverflowError, StopIteration, struct.error) as error:
            raise ValueError(f"{name}: {error}") from error
    require(fixtures["ordinary"] == fixtures["relocated"], "Fixture pair differs beyond p07 position")

    pairs, opening, later = [], [], []
    transitions = {a: {b: [] for b in CATEGORIES} for a in CATEGORIES}
    for seed in SEEDS:
        a, b = plays["ordinary"][seed], plays["relocated"][seed]
        a_metrics, b_metrics = play_metrics(a), play_metrics(b)
        transitions[a_metrics["category"]][b_metrics["category"]].append(seed)
        shared = [shot_matches(x, y) for x, y in zip(a[1], b[1])]
        opening.append(shared[0])
        later.extend(shared[1:])
        pairs.append({"seed": seed, "ordinary": a_metrics, "relocated": b_metrics,
                      "opening": {"ordinary": a[1][0], "relocated": b[1][0], "matches": shared[0]},
                      "later_shared": summarize_matches(shared[1:])})
    for name, result in arms.items():
        counts = Counter(pair[name]["category"] for pair in pairs)
        result["categories"] = {category: counts[category] for category in CATEGORIES}
        result["checked_aim_draws"] = sum(pair[name]["shots"] for pair in pairs)
        result["at_risk_after_6"] = sum(pair[name]["removed_after_6_still_at_risk"] is not None for pair in pairs)
    delta = {category: arms["relocated"]["categories"][category] - arms["ordinary"]["categories"][category]
             for category in CATEGORIES}
    return {"status": "complete", "paired_seeds": len(pairs), "arms": arms, "relocated_minus_ordinary": delta,
            "transitions_from_ordinary_to_relocated": transitions, "opening_matches": summarize_matches(opening),
            "later_shared_matches": summarize_matches(later), "pairs": pairs}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="path inside the Git checkout")
    args = parser.parse_args()
    try:
        result = compare(args.archive, args.repo)
    except (OSError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Pair verification failed: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
