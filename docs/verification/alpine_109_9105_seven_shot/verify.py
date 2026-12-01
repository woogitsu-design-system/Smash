#!/usr/bin/env python3
"""Verify the archived seven-shot Alpine 109/9105 schedule study offline."""

import argparse
import io
import json
from math import isfinite
from pathlib import Path
import struct
import subprocess
import tarfile


SOURCE = "e2707050c325930674d1c407c45904b75e37b493"
UID = 9105
DOCS = "docs/verification/alpine_109_9105_random_play"
DRIVER = "tools/gameplay/gen/random_play.gd"
BASELINE = "1a833291d3c82841be00c700d47facbbd082f8af7e3fe38c2b636544b918e9ed"
PINS = {
    "revision": SOURCE,
    "engine_sha256": "9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898",
    "variant_sha256": "3831d3370f04c3394e272a1db7cad2c8f7540390dd70dc60016df85c12b577b9",
    "stock_driver_sha256": "fbd95294d04e57fd322421f068c81def044a15588d76124598a5612210855d45",
    "lite_proof_sha256": "bfc22113d964cb6fa4e99e4072d2f3f1420f40299a3a30d4257bd582c31eb1fc",
    "full_proof_sha256": "2b3ba1af1ae4799a28ffe3e4f07a8e3c79625116d96878eb0cd034c7e9f1e77c",
}
HELDOUT = "8b2874ab4a661908b2c098adee20c148a9c8f247f57d3ed87728484c2adda743"
PROOFS = {
    "lite": "tests/gameplay/alpine_relocation_budget/seed_109_level_9105_relocated_lite.json",
    "full": "tests/gameplay/alpine_full_solver_matrix/seed_109_level_9105_relocated/beam1_offset1_full.json",
}
REQUIRED = {"terminal.json", "variant.json", "lite-proof.json", "full-proof.json", "settle.log",
            "settle20.log", "lite.log", "full.log", "same-seed.log"}
CONDITIONAL = {"heldout.log", "heldout.gd"}
SEEDS = range(1, 21)


def git_blob(repo, path):
    return subprocess.check_output(["git", "-C", str(repo), "show", f"{SOURCE}:{path}"])


def read_bundle(path, require, sha):
    files = {}
    with tarfile.open(path, "r:*") as archive:
        for entry in archive:
            require(entry.isfile() and entry.name in REQUIRED | CONDITIONAL | {"SHA256SUMS"}
                    and entry.name not in files, f"Unexpected archive entry: {entry.name}")
            with archive.extractfile(entry) as stream:
                files[entry.name] = stream.read()
    require(REQUIRED | {"SHA256SUMS"} <= files.keys(), "Missing required archive entries")
    rows = files.pop("SHA256SUMS").decode().splitlines()
    expected = {f"{sha(raw)}  {name}" for name, raw in files.items()}
    require(len(rows) == len(expected) and set(rows) == expected, "Invalid checksums or archive coverage")
    return files


def replay_counts(raw, proof, controls, cohort):
    require = cohort["require"]
    points = json.loads(proof)["shots"]
    require(len(points) == 4 and all(isinstance(point, list) and len(point) == 3
            and all(type(value) in (float, int) and isfinite(value) for value in point) for point in points),
            "Expected four finite archived aims")
    lines = raw.decode().splitlines()
    cohort["require_clean_log"](lines, "Replay")
    rows = [json.loads(line[7:]) for line in lines if line.startswith("REPLAY ")]
    require(len(rows) == 1, "Expected one REPLAY marker")
    counts = rows[0]["removed"]
    goal, supply = controls["goal_required"], controls["counting_supply"]
    require(rows[0]["won"] is True and "unfired_prefix" not in rows[0] and len(counts) == 4
            and all(type(value) is int and 0 <= value <= supply for value in counts)
            and all(value < goal for value in counts[:-1]) and counts[-1] >= goal, "Strict four-aim replay failed")
    return counts


def check_heldout_driver(stock, heldout, require, sha):
    substitutions = (
        (b"const PLAYTHROUGHS := 20\n", b"const PLAYTHROUGHS := 20\nconst FIRST_SEED := 21\n"
         b"const LAST_SEED := FIRST_SEED + PLAYTHROUGHS - 1\n", 1),
        (b'"first_seed": 1, "last_seed": PLAYTHROUGHS', b'"first_seed": FIRST_SEED, "last_seed": LAST_SEED', 1),
        (b"range(1, PLAYTHROUGHS + 1)", b"range(FIRST_SEED, LAST_SEED + 1)", 1),
        (b"incomplete(seed, seed - 1,", b"incomplete(seed, seed - FIRST_SEED,", 2),
    )
    derived = stock
    for old, new, count in substitutions:
        require(derived.count(old) == count, "Unexpected stock seed-loop source")
        derived = derived.replace(old, new)
    require(heldout == derived and sha(heldout) == HELDOUT, "Held-out driver differs beyond the frozen seed edits")


def normalize_heldout(raw, pcg, require):
    """Shift seed labels only in a copy used for the pinned 1–20 log parser."""
    rng = {seed: pcg(seed) for seed in range(21, 41)}
    lines = []
    draws = 0
    for line in raw.decode().splitlines():
        kind, _, payload = line.partition(" ")
        if kind == "F9_START":
            row = json.loads(payload)
            require((row["first_seed"], row["last_seed"]) == (21, 40), "Wrong held-out seed range")
            row.update(first_seed=1, last_seed=20)
        elif kind in {"F9_PLAY_START", "F9_AIM", "F9_LAUNCH", "F9_SHOT", "F9_PLAY"}:
            row = json.loads(payload)
            seed = row["seed"]
            require(type(seed) is int and seed in rng, "Unexpected held-out seed label")
            if kind == "F9_AIM":
                roster = row["eligible_ids"]
                require(isinstance(roster, list) and bool(roster), "Empty held-out aim roster")
                expected = (rng[seed].index(len(roster)), rng[seed].index(5))
                require(expected == (row["body_index"], row["offset_index"]),
                        f"Wrong held-out RNG draws at seed {seed}, shot {row['shot']}")
                draws += 1
            row["seed"] -= 20
        else:
            lines.append(line)
            continue
        lines.append(kind + " " + json.dumps(row))
    return "\n".join(lines).encode(), draws


def prefix_readback(original, current):
    rows = []
    for seed in SEEDS:
        old, old_shots = original[seed]
        new, new_shots = current[seed]
        predicted_shots = old_shots[:7]
        predicted_win = old["won"] and len(old_shots) <= 7
        predicted_stars = old["stars"] if predicted_win else 0
        exact_aims = [x["aim_f32_be_hex"] == y["aim_f32_be_hex"] for x, y in zip(predicted_shots, new_shots)]
        predicted_counts = [shot["removed_after"] for shot in predicted_shots]
        counts = [shot["removed_after"] for shot in new_shots]
        terminal_match = (new["won"], new["stars"], new["shots_used"]) == (
            predicted_win, predicted_stars, len(predicted_shots))
        rows.append({"seed": seed, "predicted_win": predicted_win, "predicted_stars": predicted_stars,
                     "observed_win": new["won"], "observed_stars": new["stars"], "terminal_match": terminal_match,
                     "predicted_counts": predicted_counts, "observed_counts": counts,
                     "common_aims_checked": len(exact_aims), "common_exact_aim_matches": sum(exact_aims),
                     "parity": terminal_match and counts == predicted_counts and all(exact_aims)})
    return {"predicted_wins": sum(row["predicted_win"] for row in rows),
            "predicted_three_star_wins": sum(row["predicted_stars"] == 3 for row in rows),
            "confirmed": all(row["parity"] for row in rows), "seeds": rows}


def verify(path, repo):
    filename = f"{DOCS}/compare.py"
    pair = {"__name__": "archived_pair"}
    exec(compile(git_blob(repo, filename), f"{SOURCE}:{filename}", "exec"), pair)
    cohort, native, pcg = pair["load_tools"](repo)
    require, sha = cohort["require"], cohort["sha"]
    files = read_bundle(path, require, sha)
    tx = json.loads(files["terminal.json"])
    require(all(tx[k] == v for k, v in PINS.items()), "Wrong terminal input pins")
    exits = tx["exits"]
    require(set(exits) == {"settle", "settle20", "lite", "full", "same_seed", "heldout"}
            and all(value is None or type(value) is int for value in exits.values()), "Wrong exit receipt")
    require(all(exits[name] == 0 for name in exits if name != "heldout"), "Required stage did not exit zero")
    stock_driver = git_blob(repo, DRIVER)
    require(sha(stock_driver) == PINS["stock_driver_sha256"] and sha(files["variant.json"]) == PINS["variant_sha256"],
            "Wrong stock driver or variant bytes")

    baseline = git_blob(repo, f"{DOCS}/receipts.tar.gz")
    require(sha(baseline) == BASELINE, "Wrong original pair archive")
    with tarfile.open(fileobj=io.BytesIO(baseline), mode="r:gz") as archive:
        base_raw = archive.extractfile("relocated/fixture.json").read()
        base_log = archive.extractfile("relocated/native.log").read()
    require(sha(base_raw) == pair["FIXTURES"]["relocated"], "Wrong original B fixture")
    catalog = json.loads(git_blob(repo, "data/products.json"))
    base = json.loads(base_raw)
    controls, roster = native["_controls"](base, catalog, UID, 12, sha(base_raw))
    native["_validate"](base_log, controls, roster)
    original = pair["extract_plays"](base_log, pcg, require)

    variant = json.loads(files["variant.json"])
    require((base["base_shots"], base["stars"]["two_star_max_shots"]) == (12, 9), "Wrong original schedule")
    base["base_shots"] = base["stars"]["two_star_max_shots"] = 7
    require(base == variant, "Variant differs beyond the two shot-budget fields")
    controls, roster = native["_controls"](variant, catalog, UID, 12, PINS["variant_sha256"])
    cohort["verify_stability"](UID, files, {"long_settle_passed": True}, controls)
    replays = {}
    for mode, proof_path in PROOFS.items():
        proof = files[f"{mode}-proof.json"]
        require(proof == git_blob(repo, proof_path) and sha(proof) == PINS[f"{mode}_proof_sha256"], "Wrong frozen aim proof")
        replays[mode] = replay_counts(files[f"{mode}.log"], proof, controls, cohort)
    raw = files["same-seed.log"]
    same = native["_validate"](raw, controls, roster)
    current = pair["extract_plays"](raw, pcg, require)
    prediction = prefix_readback(original, current)
    heldout = None
    if same["status"] == "pass":
        require(exits["heldout"] == 0 and CONDITIONAL <= files.keys() and tx["heldout_driver_sha256"] == HELDOUT,
                "Held-out gate was open but lacks a complete exit or pin")
        check_heldout_driver(stock_driver, files["heldout.gd"], require, sha)
        normalized, draws = normalize_heldout(files["heldout.log"], pcg, require)
        heldout = dict(native["_validate"](normalized, controls, roster), checked_aim_draws=draws, seed_range=[21, 40])
    else:
        require(exits["heldout"] is None and not CONDITIONAL.intersection(files) and tx["heldout_driver_sha256"] is None,
                "Held-out stage ran without passing the same-seed gate")
    gate = "same_seed_failed" if heldout is None else "corroborated" if heldout["status"] == "pass" else "heldout_failed"
    return {"status": gate, "strict_replays": replays, "prefix_comparison": prediction,
            "same_seed": dict(same, checked_aim_draws=sum(len(shots) for _, shots in current.values()), seed_range=[1, 20]),
            "heldout": heldout}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--repo", default=Path.cwd(), type=Path, help="path inside the Git checkout")
    args = parser.parse_args()
    try:
        print(json.dumps(verify(args.archive, args.repo), indent=2))
    except (OSError, ValueError, RuntimeError, TypeError, KeyError, tarfile.TarError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Schedule evidence incomplete or invalid: {error}\n")


if __name__ == "__main__":
    main()
