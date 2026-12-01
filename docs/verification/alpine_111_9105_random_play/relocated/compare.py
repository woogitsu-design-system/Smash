"""Read back the sealed ordinary and relocated 111/9105 F9 pair offline."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import struct
from types import ModuleType

HERE = Path(__file__).resolve().parent
A_FIXTURE = "7c248c79e33dd695b8e4cafcbd729373efa14db74a0cb348db68cdf06c378365"
B_FIXTURE = "25cddb5e246e36926a21ccf4f75a6f06f78d9830e97d02c75f715dab105f15b1"
A_LOG = "3184f56446e7bdf47c32941910563c2df7782719915f939100ef8e78292cf552"
A_MANIFEST = "b3eea6a74147eeb5632a57a1b9f64c7f9bd8dbcd13ee42613b98b991def179f0"
A_DRIVER = "fb2cbcebd5e2e72d2e1daff0d44001a7a05ec75afa9b3bf1a5b36163b9c41d0b"
A_VALIDATOR = "693bd638cf48043a2ff412f92de311fb7c7f51f026a6919a835011b4b6c10092"
B_VALIDATOR = "7c0f7b4f6c32f83fd3aece7c43f5adba118af787aca9e003d2dc2823d4148e74"
RNG_CHECK = "19ad3e7292f0cc217140e82bc236df766a413c59808bece608602e21b138b99d"
REVISION = "bdaf20bbe3b4b22994d1a67bda8059b60c8ae199"
TREE = "d3e879833558b6a3d2e33be81075865b0e28c0e6"
ENGINE = "9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898"
LAB_PATH = "tests/gameplay/levels/level_9105.json"
SEEDS = range(1, 21)
SHA = re.compile(r"[0-9a-f]{64}")
MANIFEST_ROW = re.compile(r"([0-9a-f]{64})  (?:\./)?([a-zA-Z0-9._-]+)")
REQUIRED = {
    "f9.log", "f9.exit.json", "f9.argv.json", "inputs.txt", "cleanup.json",
    "fixture-before.sha256", "fixture-after.sha256", "import.exit.json",
    "level_9105.json", "products.json", "stock.sha256", "runtime-before.jsonl",
}


def need(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def read_pinned(path: Path, expected: str) -> bytes:
    raw = path.read_bytes()
    need(digest(raw) == expected, f"unexpected digest for {path}")
    return raw


def import_pinned(path: Path, expected: str) -> ModuleType:
    content = read_pinned(path, expected)
    module = ModuleType(path.stem)
    exec(compile(content, str(path), "exec"), module.__dict__)
    return module


def load_receipt(root: Path, expected_manifest: str | None) -> tuple[dict[str, bytes], str]:
    manifest = (root / "SHA256SUMS").read_bytes()
    manifest_sha = digest(manifest)
    if expected_manifest is not None:
        need(manifest_sha == expected_manifest, "receipt manifest SHA-256 mismatch")
    files = {}
    for line in manifest.decode("utf-8").splitlines():
        match = MANIFEST_ROW.fullmatch(line)
        need(match is not None, "malformed receipt manifest path or digest")
        checksum, name = match.groups()
        need(name not in files and name not in {".", "..", "SHA256SUMS"},
             f"duplicate or invalid receipt member {name}")
        path = root / name
        need(path.is_file() and not path.is_symlink(), f"receipt member is not a regular file: {name}")
        files[name] = read_pinned(path, checksum)
    need(REQUIRED.issubset(files), "missing required receipt member")
    return files, manifest_sha


def load_arm(root: Path, stored_validation: Path, validator: ModuleType, fixture_pin: str,
             driver_pin: str, manifest_pin: str | None, a_log_pin: str | None = None) -> dict:
    files, manifest_sha = load_receipt(root, manifest_pin)
    started = {"returncode": 0, "timed_out": False, "executable_started": True}
    for path in ("import.exit.json", "f9.exit.json"):
        validator.schema(validator.read_json(files[path]), started)
    validator.schema(validator.read_json(files["cleanup.json"]),
                     {"mode": "run", "launcher_exit": 0, "owned_box_removed": True, "fixture_inventory": "restored"})
    args = validator.read_json(files["f9.argv.json"])
    argv = args["argv"]
    need(type(argv) is list and len(argv) == 10 and all(type(arg) is str for arg in argv)
         and Path(argv[0]).is_absolute() and Path(argv[7]).is_absolute()
         and argv[1:7] == ["--headless", "--path", args["cwd"], "--fixed-fps", "60", "-s"]
         and argv[8:] == ["--", "9105"] and args["timeout_seconds"] == 900,
         "unexpected diagnostic command or timeout")

    inputs = {}
    for line in files["inputs.txt"].decode("utf-8").splitlines():
        key, value = line.split()
        need(key not in inputs, f"duplicate input pin {key}")
        inputs[key] = value
    validator.schema(inputs, {"revision": REVISION, "tree": TREE, "engine": ENGINE,
                              "driver": driver_pin, "fixture": fixture_pin}, "launcher")
    need(SHA.fullmatch(inputs["launcher"]) is not None, "missing launcher SHA-256")
    for path in ("fixture-before.sha256", "fixture-after.sha256"):
        need(files[path].decode("utf-8").split() == [fixture_pin, LAB_PATH],
             f"invalid installed fixture identity in {path}")
    log_sha = digest(files["f9.log"])
    if a_log_pin is not None:
        need(log_sha == a_log_pin, "ordinary log differs from frozen A tape")
    validated = validator.validate(files["f9.log"], log_sha, started["returncode"],
                                   files["level_9105.json"], files["products.json"])
    need(validated["status"] == "complete", f"native tape did not validate: {validated.get('error')}")
    persisted = validator.read_json(stored_validation.read_bytes())
    need(json.dumps(persisted, sort_keys=True) == json.dumps(validated, sort_keys=True),
         "stored validation differs from the native readback")
    return {"files": files, "manifest_sha256": manifest_sha, "validated": validated, "inputs": inputs}


def only_p04_position(ordinary: dict, relocated: dict) -> None:
    authored = next(row for row in ordinary["products"] if row["id"] == "p04")
    moved = next(row for row in relocated["products"] if row["id"] == "p04")
    need(authored["product_id"] == moved["product_id"] == "apple_can"
         and authored["counts_for_goal"] is True and moved["counts_for_goal"] is True
         and authored["position"] == [0, 1.5345, -0.1] and moved["position"] == [-0.9, 1.0345, 0.1],
         "frozen p04 relocation changed")
    moved["position"] = authored["position"]
    need(ordinary == relocated, "fixture content differs beyond p04 position")


def shot_tape(raw: bytes, validator: ModuleType, rng_module: ModuleType) -> dict[int, list[dict]]:
    aims: dict[int, list] = {seed: [] for seed in SEEDS}
    settled: dict[int, list] = {seed: [] for seed in SEEDS}
    for line in raw.decode("utf-8").splitlines():
        kind, _, payload = line.partition(" ")
        if kind == "F9_AIM":
            row = validator.read_json(payload)
            aims[row["seed"]].append(row)
        elif kind == "F9_SHOT":
            row = validator.read_json(payload)
            settled[row["seed"]].append(row)

    plays = {}
    for seed in SEEDS:
        rng = rng_module.Pcg32(seed)
        plays[seed] = []
        for aim, shot in zip(aims[seed], settled[seed], strict=True):
            roster = aim["eligible_ids"]
            expected = (rng.index(len(roster)), rng.index(5))
            need((aim["body_index"], aim["offset_index"]) == expected,
                 f"seed {seed}, shot {shot['shot']} draws differ from pinned Godot RNG")
            plays[seed].append({
                "roster": roster, "body_index": aim["body_index"], "item_id": aim["item_id"],
                "offset_index": aim["offset_index"], "offset": aim["offset"],
                "aim_f32_be_hex": struct.pack(">fff", *aim["aim"]).hex(),
                "gain": shot["removed_after"] - shot["removed_before"], "cumulative": shot["removed_after"],
            })
    return plays


def arm_metrics(arm: dict, shots: dict[int, list[dict]]) -> dict:
    validation = arm["validated"]
    all_gains = [shot["gain"] for seed in SEEDS for shot in shots[seed]]
    return {
        "fixture_sha256": arm["inputs"]["fixture"], "manifest_sha256": arm["manifest_sha256"],
        "log_sha256": validation["log_sha256"], "f9_passed": validation["passed"],
        "wins": validation["wins"], "three_star_wins": validation["three_star_wins"],
        "total_shots": len(all_gains), "positive_shots": sum(gain > 0 for gain in all_gains),
        "zero_progress_shots": all_gains.count(0), "total_removed": sum(all_gains),
        "opening_gain_histogram": dict(sorted(Counter(shots[seed][0]["gain"] for seed in SEEDS).items())),
        "max_single_shot_gain": max(all_gains),
    }


def play_metrics(ending: dict, shots: list[dict]) -> dict:
    gains = [shot["gain"] for shot in shots]
    return {
        **ending,
        "depth_to_goal": ending["shots_used"] if ending["won"] else None,
        "opening_gain": gains[0], "max_single_shot_gain": max(gains),
        "positive_shots": sum(gain > 0 for gain in gains), "gains": gains,
    }


def selection(shot: dict) -> tuple[str, str]:
    return shot["item_id"], shot["offset"]


def compare_shot(a: dict, b: dict, shot: int) -> dict:
    return {
        "shot": shot,
        "ordered_roster_equal": a["roster"] == b["roster"],
        "roster_sizes": {"ordinary": len(a["roster"]), "relocated": len(b["roster"])},
        "body_index_equal": a["body_index"] == b["body_index"],
        "offset_index_equal": a["offset_index"] == b["offset_index"],
        "selected_item_equal": a["item_id"] == b["item_id"],
        "selected_pair_equal": selection(a) == selection(b),
        "exact_aim_equal": a["aim_f32_be_hex"] == b["aim_f32_be_hex"],
        "ordinary": a, "relocated": b,
    }


def transitions(pairs: list[dict], key) -> dict[str, list[int]]:
    groups = {"both": [], "ordinary_only": [], "relocated_only": [], "neither": []}
    for pair in pairs:
        old, new = key(pair["ordinary"]), key(pair["relocated"])
        group = "both" if old and new else "ordinary_only" if old else "relocated_only" if new else "neither"
        groups[group].append(pair["seed"])
    return groups


def comparable_counts(rows: list[dict]) -> dict:
    return {
        "shared_shots": len(rows),
        "different_ordered_roster": sum(not row["ordered_roster_equal"] for row in rows),
        "different_selected_item": sum(not row["selected_item_equal"] for row in rows),
        "different_offset_index": sum(not row["offset_index_equal"] for row in rows),
        "different_selected_pair": sum(not row["selected_pair_equal"] for row in rows),
        "different_exact_aim": sum(not row["exact_aim_equal"] for row in rows),
    }


def compare(a: dict, b: dict, validator: ModuleType, rng_module: ModuleType) -> dict:
    for name in ("products.json", "stock.sha256", "runtime-before.jsonl"):
        need(a["files"][name] == b["files"][name], f"paired stock inventory differs: {name}")
    only_p04_position(validator.read_json(a["files"]["level_9105.json"]),
                      validator.read_json(b["files"]["level_9105.json"]))
    a_shots = shot_tape(a["files"]["f9.log"], validator, rng_module)
    b_shots = shot_tape(b["files"]["f9.log"], validator, rng_module)
    pairs = []
    for seed, a_play, b_play in zip(SEEDS, a["validated"]["plays"], b["validated"]["plays"], strict=True):
        need(seed == a_play["seed"] == b_play["seed"], "completed seeds are not aligned")
        ordinary, relocated = a_shots[seed], b_shots[seed]
        shared = [compare_shot(x, y, i) for i, (x, y) in enumerate(zip(ordinary, relocated), 1)]
        pairs.append({
            "seed": seed,
            "ordinary": play_metrics(a_play, ordinary), "relocated": play_metrics(b_play, relocated),
            "opening": shared[0], "later_shared_shots": shared[1:],
        })

    ordinary = arm_metrics(a, a_shots)
    relocated = arm_metrics(b, b_shots)
    return {
        "status": "complete", "paired_seeds": len(pairs),
        "move": {"item_id": "p04", "product_id": "apple_can",
                 "ordinary_m": [0, 1.5345, -0.1], "relocated_m": [-0.9, 1.0345, 0.1]},
        "ordinary": ordinary, "relocated": relocated,
        "relocated_minus_ordinary": {name: relocated[name] - ordinary[name] for name in
                                     ("wins", "three_star_wins", "total_shots", "positive_shots", "total_removed")},
        "victory_transitions": transitions(pairs, lambda outcome: outcome["won"]),
        "three_star_transitions": transitions(pairs, lambda outcome: outcome["stars"] == 3),
        "opening_comparison": comparable_counts([row["opening"] for row in pairs]),
        "later_shared_comparison": comparable_counts([shot for row in pairs for shot in row["later_shared_shots"]]),
        "pairs": pairs,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ordinary", required=True, type=Path, help="ordinary raw receipt directory")
    parser.add_argument("--relocated", required=True, type=Path, help="relocated raw receipt directory")
    parser.add_argument("--ordinary-validation", required=True, type=Path)
    parser.add_argument("--relocated-validation", required=True, type=Path)
    parser.add_argument("--ordinary-tools", type=Path,
                        default=HERE.parent / "129-111-9105-f9-driver",
                        help="frozen A validator, RNG checker and trace_v2.gd directory")
    parser.add_argument("--relocated-manifest-sha", help="optional outer pin for relocated SHA256SUMS")
    args = parser.parse_args()
    try:
        a_validator = import_pinned(args.ordinary_tools / "validate.py", A_VALIDATOR)
        b_validator = import_pinned(HERE / "validate.py", B_VALIDATOR)
        rng = import_pinned(args.ordinary_tools / "rng-check.py", RNG_CHECK)
        driver = read_pinned(args.ordinary_tools / "trace_v2.gd", A_DRIVER)
        need(driver.count(A_FIXTURE.encode()) == 1, "expected one driver fixture pin")
        b_driver = digest(driver.replace(A_FIXTURE.encode(), B_FIXTURE.encode()))
        a = load_arm(args.ordinary, args.ordinary_validation, a_validator, A_FIXTURE,
                     A_DRIVER, A_MANIFEST, A_LOG)
        b = load_arm(args.relocated, args.relocated_validation, b_validator, B_FIXTURE,
                     b_driver, args.relocated_manifest_sha)
        result = compare(a, b, a_validator, rng)
    except (OSError, ValueError, KeyError, TypeError, IndexError, StopIteration, struct.error) as error:
        print(json.dumps({"status": "incomplete", "error": str(error)}))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
