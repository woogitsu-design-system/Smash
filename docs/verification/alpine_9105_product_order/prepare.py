"""Offline stock F4 preflight and deterministic build for the frozen 41/9105 pair."""

import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess


PLAN = Path(__file__).with_name("plan.json")
PLAN_SHA256 = "d288e8ce34e7c99be50b6f67168ff26c4bb97c7f453d4a8c4cbfbe7cdc38795c"
BENCHMARK = "tools/gameplay/gen/benchmark.py"
BENCHMARK_SHA256 = "03c65c241851051b79b7099e836cea100869ae24ac427615d9461f6633ba4132"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, indent=1) + "\n").encode("utf-8")


def require(ok, description):
    if not ok:
        raise ValueError(description)


def prepare(repo, engine=None):
    raw_plan = PLAN.read_bytes()
    require(sha(raw_plan) == PLAN_SHA256, "Frozen plan hash differs")
    plan = json.loads(raw_plan)
    expected = plan["fixture"]
    revision = plan["revision"]

    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args])

    require(git("rev-parse", f"{revision}^{{tree}}").decode().strip() == plan["tree"],
            "Pinned Git tree differs")

    def read_bound(path, digest):
        data = git("show", f"{revision}:{path}")
        require(sha(data) == digest, f"Pinned source hash differs for {path}")
        return data

    for path, digest in plan["source_sha256"].items():
        read_bound(path, digest)
    read_bound(BENCHMARK, BENCHMARK_SHA256)
    read_bound(expected["historical_ledger_repo_path"], expected["historical_ledger_sha256"])
    if engine is not None:
        require(sha(engine.read_bytes()) == plan["engine"]["sha256"], "Pinned engine binary differs")

    neutral_raw = read_bound(expected["neutral_repo_path"], expected["neutral_sha256"])
    neutral = json.loads(neutral_raw)
    require(encode(neutral) == neutral_raw, "Neutral fixture does not round-trip byte-exactly")
    products = neutral["products"]
    ids = [item["id"] for item in products]
    require(neutral["id"] == expected["level"]
            and len(ids) == len(set(ids)) == expected["objects"]
            and ids[:4] == expected["neutral_prefix"], "Unexpected neutral product sequence")
    require(neutral["goal"]["type"] == "remove_percent"
            and sum(item["counts_for_goal"] is True for item in products) == expected["effective_goal_supply"],
            "Unexpected neutral counting supply")

    reverse = copy.deepcopy(neutral)
    reverse["products"][0], reverse["products"][2] = reverse["products"][2], reverse["products"][0]
    swapped = reverse["products"]
    reverse_ids = [item["id"] for item in swapped]
    require(reverse_ids == expected["reverse_ground_prefix"] + ids[4:], "Unexpected treatment product sequence")
    require([i for i, (orig, new) in enumerate(zip(products, swapped)) if orig != new]
            == expected["changed_positions_in_array"], "Unexpected treatment product indexes")
    require({item["id"]: item for item in products} == {item["id"]: item for item in swapped}
            and {key: value for key, value in neutral.items() if key != "products"}
            == {key: value for key, value in reverse.items() if key != "products"},
            "Treatment changed authored fixture fields")
    reverse_raw = encode(reverse)
    require(sha(reverse_raw) == expected["reverse_ground_sha256"], "Treatment fixture hash differs")

    return plan, {"neutral": neutral_raw, "reverse_ground": reverse_raw}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="Git checkout containing the pinned revision")
    parser.add_argument("--engine", type=Path, help="optionally verify the engine's exact bytes without running it")
    parser.add_argument("--out", type=Path, help="new directory for the two exact fixture files")
    args = parser.parse_args()
    try:
        plan, fixtures = prepare(args.repo, args.engine)
        if args.out is not None:
            args.out.mkdir()
            for arm, raw in fixtures.items():
                with (args.out / f"{arm}.json").open("xb") as file:
                    file.write(raw)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps({
        "plan_sha256": PLAN_SHA256,
        "revision": plan["revision"],
        "tree": plan["tree"],
        "benchmark_sha256": BENCHMARK_SHA256,
        "fixture_sha256": {arm: sha(raw) for arm, raw in fixtures.items()},
        "engine_checked": args.engine is not None,
        "pairs": plan["controls"]["fixed_pairs"],
    }, indent=2))


if __name__ == "__main__":
    main()
