#!/usr/bin/env python3
"""Verify the five archived seed-104 random-play cases without Godot."""

import argparse
import hashlib
import json
from math import isfinite
from pathlib import Path
import re
import subprocess
import tarfile


SOURCE = "a8caad4d5ba0b95f87209fa457a046448e44692e"
ENGINE = "4.6.stable.official.89cea1439"
ENGINE_SHA = "9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898"
FIXTURES = {
    9100: "a2c3c6d63c36bf5696585bc8f18962f22a9d205d08526fafbeeba6214ee06ed1",
    9102: "5e7c411003ffe096a247e7cfcb45279dda6157ec5b26871d8d202fbc55783bc6",
    9104: "be2baa457ecd808f4dc82dee5e9180cbd319374651db678b9aa718d3be956e50",
    9113: "aef59876f51bd3a8c632606bd11c2887ec3e286ea03d90bd02da160e8977dc5b",
    9116: "e151145199d0517e7e3ddd604adae69db7e13562d9ea7344c1939653b6617135",
}
CASE_FILES = (
    "fixture.json", "stock.json", "f9.json", "native.log", "run.json",
    "solve.json", "replay.log", "settle.log", "settle20.log", "profile.log",
)
HEX = r"[0-9a-f]{64}"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_bundle(path):
    expected = {"catalog.json", *(f"{uid}/{name}" for uid in FIXTURES for name in CASE_FILES)}
    artifacts = {}
    with tarfile.open(path, "r:*") as archive:
        for entry in archive:
            require(entry.isfile() and entry.name in expected | {"SHA256SUMS"}
                    and entry.name not in artifacts, f"Unexpected archive member: {entry.name}")
            with archive.extractfile(entry) as stream:
                artifacts[entry.name] = stream.read()
    require(set(artifacts) == expected | {"SHA256SUMS"}, "Missing archive entries")
    manifest = {}
    for line in artifacts.pop("SHA256SUMS").decode().splitlines():
        match = re.fullmatch(rf"({HEX}) [ *](.+)", line)
        require(match is not None, f"Malformed checksum row: {line!r}")
        digest, name = match.groups()
        require(name not in manifest, f"Duplicate checksum row: {name}")
        manifest[name] = digest
    require(set(manifest) == expected, "Checksum coverage differs from artifact list")
    for name, digest in manifest.items():
        require(sha(artifacts[name]) == digest, f"Checksum mismatch: {name}")
    return artifacts


def git_blob(repo, path):
    return subprocess.check_output(["git", "-C", str(repo), "show", f"{SOURCE}:{path}"])


def git_module(repo, path):
    filename = f"{SOURCE}:{path}"
    namespace = {"__name__": "archived_verifier", "__file__": filename}
    exec(compile(git_blob(repo, path), filename, "exec"), namespace)
    return namespace


def require_clean_log(lines, name):
    for line in lines:
        if line.lstrip().startswith(("ERROR:", "SCRIPT ERROR:", "Parse Error:", "Replay failed:")):
            require(re.fullmatch(r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.", line),
                    f"{name} error: {line}")


def verify_stability(uid, case, stock, controls):
    require(stock.get("long_settle_passed") is True, "Missing targeted long stability pass")
    for name, duration in (("settle.log", "3.5"), ("settle20.log", "20.0")):
        lines = case[name].decode().splitlines()
        require_clean_log(lines, name)
        results = [line for line in lines if line.startswith(("PASS level ", "FAIL level "))]
        max_moves = [line for line in lines if line.startswith("LAB level ")]
        match = re.fullmatch(rf"LAB level {uid} max displacement (\d+\.\d{{2}}) mm", max_moves[0]) if len(max_moves) == 1 else None
        require(match is not None and float(match[1]) <= 10, f"Invalid strict displacement in {name}")
        outcome = re.compile(
            rf"PASS level {uid} stability: {controls['objects']} objects, {re.escape(duration)} s, "
            r"max move h=\d+\.\d mm v=\d+\.\d mm, max tilt \d+\.\d{2} deg, "
            r"removed=0 damaged=0 state=READY"
        )
        require(len(results) == 1 and outcome.fullmatch(results[0])
                and [line for line in lines if line.startswith("stability:")]
                == ["stability: 1 level(s), 0 failure(s)"], f"Invalid stock stability result in {name}")


def verified_replay(uid, stock, proof, replay, controls):
    require(stock["id"] == uid and stock["failed_filter"] is None and "error" not in stock
            and stock["three_star_replay"] is True and "unfired_prefix" not in stock,
            "Expected a completed stock F8 pass")
    lines = replay.splitlines()
    require_clean_log(lines, "Replay")
    rows = [json.loads(line[7:]) for line in lines if line.startswith("REPLAY ")]
    require(len(rows) == 1, "Expected one REPLAY record")
    row = rows[0]
    counts = row["removed"]
    shots = proof["shots"]
    cap = controls["three_star_cap"]
    goal = controls["goal_required"]
    supply = controls["counting_supply"]
    require(row["won"] is True and "unfired_prefix" not in row
            and isinstance(counts, list) and isinstance(shots, list)
            and counts == stock["removed_on_replay"] and 1 <= len(counts) == len(shots) <= cap
            and all(type(value) is int and 0 <= value <= supply for value in counts)
            and counts[-1] >= goal, "Strict stock replay does not match stored result")
    require(all(value < goal for value in counts[:-1]), "Stock replay reached quota before the final shot")
    require(proof["level"] == uid and proof["required"] == goal and proof["solved"] is True
            and proof["stars"] == 3 and proof["shots_used"] == len(shots)
            and proof["three_star_max_shots"] == cap
            and type(proof["removed"]) is int and goal <= proof["removed"] <= supply
            and all(isinstance(point, list) and len(point) == 3
                    and all(type(x) in (int, float) and isfinite(x) for x in point) for point in shots),
            "Invalid exact stock solve proof")
    progress = [0, *counts]
    require(not any(a == b == c for a, b, c in zip(progress, progress[1:], progress[2:])),
            "Stock replay fails the F8 progress gate")
    return counts


def verify_rng(raw, pcg, seeds):
    generators = {seed: pcg(seed) for seed in seeds}
    seen = set()
    draws = 0
    for line in raw.decode().splitlines():
        if not line.startswith("F9_AIM "):
            continue
        aim = json.loads(line[7:])
        seed = aim["seed"]
        rng = generators[seed]
        expected = (rng.index(len(aim["eligible_ids"])), rng.index(5))
        require(expected == (aim["body_index"], aim["offset_index"]),
                f"Wrong RNG draws for seed {seed}, shot {aim['shot']}")
        seen.add(seed)
        draws += 1
    require(seen == set(seeds), "Incomplete set of seeded RNG streams")
    return draws


def verify(path, repo):
    artifacts = read_bundle(path)
    catalog = artifacts["catalog.json"]
    require(catalog == git_blob(repo, "data/products.json"), "Catalog differs from pinned source")
    catalog_sha = sha(catalog)
    driver_sha = sha(git_blob(repo, "tools/gameplay/gen/random_play.gd"))
    native = git_module(repo, "tools/gameplay/gen/random_play.py")
    pcg = git_module(repo, "docs/verification/alpine_111_9105_random_play/rng-check.py")["Pcg32"]
    seeds = list(range(1, native["PLAY_COUNT"] + 1))
    cases = []
    for uid, expected_fixture in FIXTURES.items():
        try:
            case = {name: artifacts[f"{uid}/{name}"] for name in CASE_FILES}
            fixture_sha = sha(case["fixture.json"])
            require(fixture_sha == expected_fixture, "Fixture differs from historical calibrated bytes")
            stock = json.loads(case["stock.json"])
            run = json.loads(case["run.json"])
            require(set(run) == {"engine", "fingerprint"} and run["engine"] == ENGINE
                    and re.fullmatch(HEX, run["fingerprint"]), "Invalid stock run fingerprint")
            controls, roster = native["_controls"](
                json.loads(case["fixture.json"]), json.loads(catalog), uid, stock["required"], fixture_sha
            )
            verify_stability(uid, case, stock, controls)
            replay = verified_replay(uid, stock, json.loads(case["solve.json"]), case["replay.log"].decode(), controls)
            receipt = json.loads(case["f9.json"])
            require(receipt["id"] == uid and type(receipt["native_exit"]) is int
                    and receipt["native_exit"] == 0 and "error" not in receipt
                    and re.fullmatch(r"random-play-attempt-[a-zA-Z0-9_]+", receipt["attempt"]),
                    "Expected one completed F9 receipt")
            key = {
                "fixture_sha256": fixture_sha, "stock_result_sha256": sha(case["stock.json"]),
                "catalog_sha256": catalog_sha, "driver_sha256": driver_sha,
                "engine_sha256": ENGINE_SHA, "benchmark_fingerprint": run, "seeds": seeds,
            }
            raw = case["native.log"]
            require(receipt["key"] == key and receipt["native_log_sha256"] == sha(raw),
                    "F9 receipt input or log hash mismatch")
            summary = native["_validate"](raw, controls, roster)
            require(all(type(receipt.get(k)) is type(v) and receipt[k] == v for k, v in summary.items()),
                    "F9 receipt differs from native readback")
            draws = verify_rng(raw, pcg, seeds)
            cases.append({"id": uid, "fixture_sha256": fixture_sha, "stock_replay": replay,
                          **summary, "checked_aim_draws": draws})
        except (KeyError, TypeError, ValueError, RuntimeError, OverflowError) as exc:
            raise ValueError(f"Lab {uid}: {exc}") from exc
    return {
        "cases": cases,
        "total": {"boards": len(cases), "plays": sum(row["completed"] for row in cases),
                  "passed": sum(row["status"] == "pass" for row in cases),
                  "failed": sum(row["status"] == "fail" for row in cases),
                  "checked_aim_draws": sum(row["checked_aim_draws"] for row in cases)},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="path inside the Git checkout")
    args = parser.parse_args()
    try:
        result = verify(args.archive, args.repo)
    except (OSError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Evidence verification failed: {exc}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
