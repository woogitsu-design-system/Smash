"""Audit the matched Alpine 120/9109 stock and prefix-constrained searches."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re
import struct
import subprocess
import sys


HERE = Path(__file__).resolve().parent
WORK = HERE.parent
REPO = WORK / "Snack-smash"
PLAN = WORK / "100-transfer-plan"
RUNNER = WORK / "100-transfer-runner"
SEED, LEVEL, REQUIRED, SUPPLY, CAP = 120, 9109, 10, 11, 8
TARGET = 7
WINDOW = [6, 8]
FIXTURE_SHA = "a653763c4a638bb8e1fa112f190ed83b0314223d3f38087a46c92d1a69b3e95b"
RAW_FIXTURE_SHA = "a4db77e5797abb4087f8ba1dd329cc0036cb8310c29cb3402c04982931e1f5a7"
RUNTIME_ANCHOR = "c9b6a33ae7e914bc146d5567c4a278d21b0441a1"
ENGINE_VERSION = "4.6.stable.official.89cea1439"
ENGINE_SHA = "9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898"
FREEZE_SHA = "d18620298e1bf637a9b5df271433ed21a063f2d5262c38bb348ae1b39978346c"
PLAN_SHA = "fdb9d220ea250f447a6b45dbb619756f3bae4370b8182438c022fd83a14286a7"
COMMAND_SHA = "4febab236d7355e1ae057d06a2d01076db437507977f212a271da2dc71a73864"
CASE_SHA = "5f0f6f66ef46c3918227e4dfd177af0b40f37a6b5541a304b3621275e8073e11"
STOCK_SEARCH = "tests/gameplay/slow_solvability.gd"
REPLAY_SCRIPT = "tools/gameplay/gen/replay_progress.gd"
DRIVERS = ("prefix_search.gd", "run_prefix_search.gd", "transfer_case.gd")
ARMS = ("stock", "prefix")
SEARCH_STATUS = {"provisional_win": 0, "exhausted": 1, "incomplete": 2}
REJECTIONS = {"unfired", "loss", "decreasing", "opening", "stall", "early_win", "non_three_star", "invalid_native"}
SEARCH_CONTROLS = {
    "seed": SEED, "level": LEVEL, "fixture_sha256": FIXTURE_SHA, "required": REQUIRED,
    "three_star_max_shots": CAP, "target_depth": TARGET, "target_window": WINDOW,
    "beam": 3, "offsets": 1, "batch_size": 40, "mode": "full", "hud": False,
    "opening_share_limit": 0.65, "max_consecutive_stalls": 1,
}


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def decode(raw):
    def invalid_constant(value):
        raise ValueError(f"invalid JSON number {value}")

    result = json.loads(raw, object_pairs_hook=unique_object, parse_constant=invalid_constant)
    need(isinstance(result, dict), "expected a JSON object")
    return result


def read(path):
    return decode(path.read_bytes())


def fields(actual, expected, message):
    for key, value in expected.items():
        observed = actual.get(key)
        need(type(observed) is type(value) and observed == value, f"{message}: {key} differs")


def nonnegative_int(value):
    return type(value) is int and value >= 0


def exact_aim(point):
    need(isinstance(point, list) and len(point) == 3
         and all(type(value) in (float, int) and isfinite(value) for value in point),
         "aim must contain three finite numbers")
    data = struct.pack(">fff", *point)
    need(tuple(point) == struct.unpack(">fff", data), "aim does not preserve exact float32 values")
    return data.hex()


def aim_bits(aims):
    need(isinstance(aims, list) and 0 <= len(aims) <= CAP, "invalid aim list or cap")
    return [exact_aim(point) for point in aims]


def native_lines(path):
    lines = path.read_text().splitlines()
    banners = [line for line in lines if line.startswith("Godot Engine ")]
    need(len(banners) == 1 and banners[0].startswith(f"Godot Engine v{ENGINE_VERSION} - "),
         f"{path.name}: pinned Godot banner absent")
    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith(("SCRIPT ERROR:", "ERROR:", "Parse Error", "Replay failed:", "Replay stalled", "FATAL")):
            need(re.fullmatch(r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.", stripped)
                 is not None, f"{path.name}: native error: {line}")
    return lines


def validate_counts(counts):
    need(isinstance(counts, list) and len(counts) <= CAP
         and all(nonnegative_int(count) and count <= SUPPLY for count in counts),
         "prefix counts must be integers within fixture supply and shot cap")


def route_checks(counts):
    validate_counts(counts)
    need(counts, "winning route did not report its final prefix")
    from_zero = [0, *counts]
    depth = len(counts)
    qualified = {
        "depth": depth,
        "first_shot_removals": counts[0],
        "within_window": WINDOW[0] <= depth <= WINDOW[1],
        "opening_pass": 100 * counts[0] <= 65 * REQUIRED,
        "progress_pass": not any(before == middle == after
                                 for before, middle, after in zip(from_zero, from_zero[1:], from_zero[2:])),
        "nondecreasing": all(before <= after for before, after in zip(counts, counts[1:])),
        "first_crossing_final": counts[-1] >= REQUIRED and all(value < REQUIRED for value in counts[:-1]),
    }
    qualified["qualified"] = all(qualified[key] for key in ("within_window", "opening_pass", "progress_pass",
                                                            "nondecreasing", "first_crossing_final"))
    return qualified


def replay_packet(log_path, aims):
    lines = native_lines(log_path)
    records = [decode(line[7:]) for line in lines if line.startswith("REPLAY ")]
    need(len(records) == 1, "stock replay requires one terminal REPLAY record")
    record = records[0]
    need(set(record) in ({"removed", "won"}, {"removed", "won", "unfired_prefix"})
         and type(record["won"]) is bool, "malformed stock replay record")
    counts = record["removed"]
    validate_counts(counts)
    stored = len(aim_bits(aims))
    need(0 < stored <= CAP, "stock replay lacks exact aims")
    if "unfired_prefix" in record:
        unfired = record["unfired_prefix"]
        need(not record["won"] and type(unfired) is int and unfired == len(counts) + 1 <= stored,
             "invalid stock unfired-prefix marker")
        return {"outcome": "early_terminal", "record": record, "checks": None}
    need(len(counts) == stored, "stock replay does not account for every recorded prefix")
    if not record["won"]:
        return {"outcome": "unverified_route", "record": record, "checks": None}
    need(counts[-1] >= REQUIRED, "claimed stock win finished below the fixture goal")
    checks = route_checks(counts)
    return {"outcome": "qualified_win" if checks["qualified"] else "nonqualifying_win",
            "record": record, "checks": checks}


def differences(provisional, observed):
    return {"counts_match": provisional == observed,
            "shared_prefix_differences": [{"shot": shot, "provisional": guessed, "fresh": actual}
                                          for shot, (guessed, actual) in enumerate(zip(provisional, observed), 1)
                                          if guessed != actual],
            "unobserved_provisional_suffix": provisional[len(observed):]}


def rejection_counts(row, label):
    counts = row[label]
    need(isinstance(counts, dict) and set(counts) == REJECTIONS and all(map(nonnegative_int, counts.values())),
         f"invalid {label} tally at depth {row['depth']}")
    return sum(counts.values())


def depth_accounting(packet):
    rows = packet["depth_rows"]
    status = packet["status"]
    need(isinstance(rows, list) and len(rows) <= CAP and (rows or status == "incomplete"),
         "invalid searched-depth ledger")
    parents = 1
    names = ("parents", "candidate_simulations", "predicted_eligible", "exact_replays", "exact_eligible", "retained")
    for depth, row in enumerate(rows, 1):
        complete = status != "incomplete" or depth < len(rows)
        need(isinstance(row, dict) and type(row["depth"]) is int and row["depth"] == depth
             and all(nonnegative_int(row[name]) for name in names), "invalid or out-of-order depth row")
        need(0 < parents <= 3 and row["parents"] == parents and row["retained"] <= 3,
             f"beam parents or retention differ at depth {depth}")
        candidate, exact = row["candidate_simulations"], row["exact_replays"]
        predicted, eligible = row["predicted_eligible"], row["exact_eligible"]
        sum_candidates = predicted + rejection_counts(row, "predicted_rejections")
        sum_exact = eligible + rejection_counts(row, "exact_rejections")
        uncharged_error = int(not complete and row["exact_rejections"]["invalid_native"] == 1
                              and sum_exact == exact + 1)
        need(exact + uncharged_error <= min(5, predicted) and row["retained"] <= eligible
             and sum_candidates <= candidate <= 150 * parents and sum_exact <= exact + uncharged_error,
             f"charged search tally does not reconcile at depth {depth}")
        if complete:
            won = status == "provisional_win" and depth == len(rows)
            need(sum_candidates == candidate and sum_exact == exact and eligible == row["retained"] + int(won),
                 f"completed search row has unaccounted work at depth {depth}")
            need(not row["predicted_rejections"]["invalid_native"] and not row["exact_rejections"]["invalid_native"],
                 "completed search charged an invalid native simulation")
        parents = row["retained"]
    if status == "exhausted":
        need(len(rows) == CAP or parents == 0, "search claims exhaustion while an in-budget retained beam remains")
    root = packet["root_replays"]
    need(type(root) is int and (root == 1 or (root == 0 and status == "incomplete" and not rows)),
         "root replay accounting differs")
    expected = {key: sum(row[key] for row in rows) for key in ("candidate_simulations", "exact_replays")}
    fields(packet, expected | {"search_simulations": root + sum(expected.values())}, "search accounting")
    return rows


def search_packet(packet):
    fields(packet, SEARCH_CONTROLS, "search controls")
    status = packet["status"]
    need(status in SEARCH_STATUS, "unsupported search disposition")
    rows = depth_accounting(packet)
    bits = aim_bits(packet["shots"])
    counts = packet["prefix_counts"]
    validate_counts(counts)
    if status == "provisional_win":
        need(len(rows) == len(bits) == len(counts), "saved aims, prefix counts and winner depth disagree")
        checks = route_checks(counts)
        need(checks["qualified"], "provisional win did not satisfy the frozen predicates")
    else:
        need(not bits and not counts, "a search without a provisional win emitted a proof route")
        checks = None
    if status == "incomplete":
        need(isinstance(packet.get("error"), str) and packet["error"], "incomplete search has no diagnostic")
    return {"status": status, "counts": counts, "checks": checks, "aim_f32_be_hex": bits}


def manifest(path, root, expected=None):
    if expected is not None:
        need(digest(path) == expected, f"manifest changed: {path.name}")
    pins = {}
    for line in path.read_text().splitlines():
        value, name = line.split(maxsplit=1)
        source = (root / name).resolve()
        need(source not in pins and digest(source) == value, f"pinned file differs: {name}")
        pins[source] = value
    return pins


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", "-C", REPO, *args])


def stock_search_packet(proof_file, log, exit_code):
    proof = read(proof_file)
    fields(proof, {"level": LEVEL, "required": REQUIRED, "three_star_max_shots": CAP, "hash": ""},
           "stock search proof")
    need(type(proof["solved"]) is bool and type(exit_code) is int and exit_code in (0, 1)
         and all(nonnegative_int(proof[key]) for key in ("stars", "shots_used", "removed", "sims"))
         and 0 <= proof["removed"] <= SUPPLY and proof["sims"] > 0, "invalid stock proof counters")
    aims = proof["shots"]
    bits = aim_bits(aims)
    need(proof["shots_used"] <= len(bits), "stock shots_used exceeds recorded aims")
    lines = native_lines(log)
    marks = [line.strip() for line in lines if line.startswith(("PASS level ", "FAIL level "))]
    results = [line.strip() for line in lines if line.startswith("solvability: ")]
    tally = rf"{proof['removed']}/{REQUIRED} removed, {proof['sims']} sims, [0-9]+(?:\.[0-9]+)?s\)"
    if exit_code == 0:
        need(proof["solved"] and proof["stars"] == 3 and 0 < proof["shots_used"] <= len(bits)
             and proof["removed"] >= REQUIRED, "stock win proof is contradictory")
        status = "stock_win"
        marker = rf"PASS level {LEVEL} 3★ in {proof['shots_used']} shot\(s\) \(limit {CAP}, {tally}:.*"
    else:
        need(not proof["solved"] and proof["stars"] == 0, "stock miss proof is contradictory")
        status = "exhausted"
        marker = rf"FAIL level {LEVEL} no solution within {CAP} shots \(best {tally}"
    need(len(marks) == 1 and re.fullmatch(marker, marks[0])
         and results == [f"solvability: 1 level(s), {exit_code} failure(s)"],
         "stock solve markers disagree with proof or exit")
    return {"status": status, "search_simulations": proof["sims"], "aim_f32_be_hex": bits,
            "search_removed": proof["removed"], "search_shots_used": proof["shots_used"],
            "proof_sha256": digest(proof_file), "log_sha256": digest(log), "proof": proof}


def transfer_proof(path, packet, report_file):
    proof = read(path)
    fields(proof, {"schema": 1, "seed": SEED, "level": LEVEL, "fixture_sha256": FIXTURE_SHA,
                   "required": REQUIRED, "three_star_max_shots": CAP, "source_report_sha256": digest(report_file)},
           "experimental exact proof")
    need(aim_bits(proof["shots"]) == aim_bits(packet["shots"]) and proof["shots"] == packet["shots"]
         and proof["shots"], "experimental proof does not preserve the source's exact aim order")
    return proof


def compare_arms(stock, prefix):
    complete = {"qualified", "nonqualifying", "exhausted"}
    if any(arm["status"] not in complete for arm in (stock, prefix)):
        return {"pair_outcome": "incomplete", "complete_arms": sum(arm["status"] in complete for arm in (stock, prefix)),
                "pair_denominator": 1, "primary_success": None}
    s, p = (arm["status"] == "qualified" for arm in (stock, prefix))
    outcome = {(True, True): "both_qualify", (True, False): "only_stock_qualifies",
               (False, True): "only_prefix_qualifies", (False, False): "neither_qualifies"}[s, p]
    comparison = {"pair_outcome": outcome, "complete_arms": 2, "pair_denominator": 1,
                  "primary_success": outcome == "only_prefix_qualifies"}
    if all(arm.get("fresh_replay") is not None for arm in (stock, prefix)):
        bits_s = stock["search"]["aim_f32_be_hex"]
        bits_p = prefix["search"]["aim_f32_be_hex"]
        same = next((index for index, (a, b) in enumerate(zip(bits_s, bits_p)) if a != b),
                    min(len(bits_s), len(bits_p)))
        counts_s = stock["fresh_replay"]["record"]["removed"]
        counts_p = prefix["fresh_replay"]["record"]["removed"]
        comparison["exact_route_comparison"] = {
            "same_ordered_aims": bits_s == bits_p,
            "shared_exact_aim_prefix_length": same,
            "shared_executed_prefixes": min(same, len(counts_s), len(counts_p)),
            "differences_on_shared_exact_prefixes": [
                {"shot": shot, "stock": a, "prefix": b}
                for shot, (a, b) in enumerate(zip(counts_s[:same], counts_p[:same]), 1) if a != b
            ],
        }
    return comparison


def historical_context(plan, evidence):
    prior = plan["prior_historical_context"]
    logs = {key: Path(prior[key]["path"]) for key in ("proof", "log", "result", "stock_profile", "stock_result")}
    need(all(evidence[path] == prior[key]["sha256"] for key, path in logs.items()),
         "historical comparator pin differs")
    proof = read(logs["proof"])
    fields(proof, {"level": LEVEL, "required": REQUIRED, "three_star_max_shots": CAP, "solved": True,
                   "shots_used": 4, "stars": 3, "removed": REQUIRED, "sims": 68, "hash": ""},
           "historical stock 1×1 proof")
    result = replay_packet(logs["log"], proof["shots"])
    fields(result, {"record": {"removed": [3, 5, 8, 10], "won": True}, "outcome": "nonqualifying_win"},
           "historical stock 1×1 replay")
    fields(read(logs["result"]), {"beam": 1, "offsets": 1, "search_sims": 68, "proof_sha256": digest(logs["proof"]),
                                  "replay": result["record"]}, "historical stock 1×1 receipt")
    profile = [4, 6, 8, 11]
    fields(read(logs["stock_result"]), {"id": LEVEL, "failed_filter": 6, "long_settle_passed": True,
                                       "profile": profile}, "historical F6 receipt")
    line = next(line for line in native_lines(logs["stock_profile"]) if line.startswith(f"PROFILE L{LEVEL} "))
    need("counting=11 required=9" in line and "removed-after-shot=[4, 6, 8, 11]" in line,
         "historical stock F6 profile contradicts receipt")
    return {"role": "context_only", "beam": 1, "offsets": 1, "search_simulations": 68,
            "independent_prefixes_completed": 4, "aim_f32_be_hex": aim_bits(proof["shots"]), "replay": result,
            "stock_f6_profile": profile, "stock_f6_first_crossing": 4}


def check_preflight(pre, fixture):
    frozen = manifest(PLAN / "freeze.sha256", PLAN, FREEZE_SHA)
    evidence = manifest(PLAN / "evidence.sha256", PLAN)
    source = manifest(PLAN / "source.sha256", REPO)
    launcher = manifest(RUNNER / "launcher.sha256", RUNNER, pre["launcher_manifest_sha256"])
    plan_path, commands_path, case_path = (PLAN / name for name in ("plan.json", "commands.json", "case.json"))
    plan, commands, case = (read(path) for path in (plan_path, commands_path, case_path))
    engine = Path(plan["engine"]["path"])
    fields(pre, {
        "runtime_anchor": RUNTIME_ANCHOR, "freeze_sha256": FREEZE_SHA, "plan_sha256": PLAN_SHA,
        "commands_sha256": COMMAND_SHA, "case_sha256": CASE_SHA, "command_templates": commands, "arm_order": list(ARMS),
        "checker_sha256": digest(Path(__file__).resolve()), "scope": {"seed": SEED, "level": LEVEL},
        "fixture_source": plan["fixture"]["path"], "fixture_sha256": FIXTURE_SHA,
        "sandbox": "/tmp/ssbox/lead", "engine": str(engine), "engine_version": ENGINE_VERSION,
        "engine_sha256": ENGINE_SHA, "fixed_fps": 60, "campaign_index_sha256": source[REPO / "data/levels/index.json"],
        "stock_native_sha256": {name: source[REPO / name] for name in (STOCK_SEARCH, REPLAY_SCRIPT)},
        "frozen_evidence_files": len(evidence), "controls": plan["controls"], "search": plan["search"],
        "replay": plan["replay"], "historical": plan["prior_historical_context"],
    }, "preflight")
    need(frozen[plan_path] == PLAN_SHA and frozen[commands_path] == COMMAND_SHA and frozen[case_path] == CASE_SHA
         and launcher[Path(__file__).resolve()] == pre["checker_sha256"] and launcher[PLAN / "freeze.sha256"] == FREEZE_SHA
         and evidence[engine] == ENGINE_SHA and plan["slot_denominator"] == 1
         and plan["eligible_slots"] == [[SEED, LEVEL]] and plan["excluded_development_slots"] == [[121, 9107]],
         "launcher, frozen case, denominator or engine pin differs")
    fields(case, plan["controls"] | {"seed": SEED, "level": LEVEL, "fixture_sha256": FIXTURE_SHA,
                                     "fixture_resource": "res://tests/gameplay/levels/level_9109.json"}, "shared native case")
    need(set(pre["driver_files"]) == set(DRIVERS), "experimental overlay inventory differs")
    for name, row in pre["driver_files"].items():
        path = WORK / "100-transfer-native" / name
        fields(row, {"source": str(path), "sha256": launcher[path], "resource": f"tools/verification/{name}"},
               "experimental overlay")
    revision = pre["revision"]
    need(isinstance(revision, str) and re.fullmatch(r"[a-f0-9]{40}", revision), "launch revision invalid")
    git("merge-base", "--is-ancestor", RUNTIME_ANCHOR, revision)
    equivalence = plan["source_equivalence"]
    changes = sorted(git("diff", "--name-only", RUNTIME_ANCHOR, revision, "--", ".", ":!docs").decode().splitlines())
    need(changes == pre["allowed_non_docs_changes"] and set(changes) <= set(equivalence["allowed_non_docs_changes"])
         and not git("diff", "--name-only", RUNTIME_ANCHOR, revision, "--", *equivalence["identical_paths"]),
         "native runtime differs from frozen anchor")
    need(all(sha256(git("show", f"{revision}:{path.relative_to(REPO).as_posix()}")).hexdigest() == value
             for path, value in source.items()), "frozen runtime source blob differs")
    need(digest(fixture) == frozen[Path(pre["fixture_source"])] == FIXTURE_SHA
         and evidence[Path(plan["published_calibrated_fixture"]["path"])] == FIXTURE_SHA,
         "archived installed fixture differs")
    raw_source = Path(plan["published_raw_fixture"]["path"])
    need(evidence[raw_source] == RAW_FIXTURE_SHA, "archived draft fixture differs")
    check_fixture_controls(read(fixture), read(raw_source), plan["controls"]["target_ids"])
    return historical_context(plan, evidence)


def check_fixture_controls(board, raw, target_ids):
    fields(board, {"id": LEVEL, "world": "alpine", "base_shots": 15}, "frozen fixture")
    fields(board["goal"], {"type": "remove_percent", "required": REQUIRED, "percent": 90}, "calibrated goal")
    fields(raw["goal"], {"type": "remove_percent", "required": 9, "percent": 75}, "raw draft goal")
    fields(board["stars"], {"three_star_max_shots": CAP}, "fixture shot cap")
    targets = [row["id"] for row in board["products"] if row.get("counts_for_goal", True)
               and not row.get("protected", False)]
    need(len(board["products"]) == 27 and targets == target_ids and len(targets) == SUPPLY
         and (SUPPLY * board["goal"]["percent"] + 99) // 100 == REQUIRED
         and not board.get("ball_sequence") and not board["platform"].get("turn_step_degrees")
         and not any(row.get("protected", False) for row in board["products"])
         and raw | {"goal": board["goal"]} == board, "fixture geometry or ordinary effective goal differs")


def command_argv(pre, arm, stage, path):
    base = [pre["engine"], "--headless", "--path", pre["sandbox"], "--fixed-fps", str(pre["fixed_fps"]), "-s"]
    if stage == "replay":
        return base + [f"res://{REPLAY_SCRIPT}", "--", str(LEVEL), str(path)]
    if arm == "stock":
        return base + [f"res://{STOCK_SEARCH}", "--", str(LEVEL), str(LEVEL), str(path.parent)]
    return base + ["res://tools/verification/run_prefix_search.gd", "--", str(path)]


def stage_receipt(folder, pre, arm, stage, destination):
    stage_dir = folder / stage
    log = stage_dir / f"{stage}.log"
    receipt = read(stage_dir / f"{stage}.native.json")
    commands = pre["command_templates"]
    command = commands[f"{arm}_search" if stage == "search" else stage]
    fields(receipt, {
        "arm": arm, "stage": stage, "status": "completed", "argv": command_argv(pre, arm, stage, destination),
        "environment": command["environment"], "timeout_s": command["timeout_s"],
        "fixture_sha256": FIXTURE_SHA, "fixture_sha256_before": FIXTURE_SHA, "fixture_sha256_after": FIXTURE_SHA,
        "log_sha256": digest(log), "cleared_environment": commands["clear_env_prefixes"] + commands["clear_env_names"],
        "quiet_before_native": True, "quiet_after_native": True, "user_data_removed": True,
    }, f"{arm} {stage} native receipt")
    paths = receipt["user_data_environment"]
    need(isinstance(paths, dict) and set(paths) == set(commands["xdg_keys"]), "private XDG path names differ")
    parents = {Path(path).parent for path in paths.values()}
    need(len(parents) == 1, "XDG paths do not share one private parent")
    home, = parents
    need(home.parent == stage_dir and home.name.startswith(f".{stage}-userdata-")
         and not home.exists() and not home.is_symlink()
         and all(Path(path) == home / key.split("_")[1].lower() for key, path in paths.items()),
         "XDG path not private or restored")
    value = digest(destination)
    if stage == "replay":
        fields(receipt, {"proof_sha256_before": value, "proof_sha256_after": value, "exit": 0}, "stock replay inputs")
    elif arm == "stock":
        fields(receipt, {"proof_sha256": value}, "stock search proof digest")
    else:
        drivers = {name: row["sha256"] for name, row in pre["driver_files"].items()}
        fields(receipt, {"report_sha256": value, "driver_sha256_before": drivers,
                         "driver_sha256_after": drivers}, "prefix search overlay")
    return receipt


def independent_arm(folder, pre, arm, *, permit_incomplete=False):
    stage = folder / "search"
    proof_file = stage / f"solution_{LEVEL}.json"
    report_file = stage / "report.json"
    log = stage / "search.log"
    if arm == "stock":
        receipt = stage_receipt(folder, pre, arm, "search", proof_file)
        search = stock_search_packet(proof_file, log, receipt["exit"])
        proof = search.pop("proof")
    else:
        receipt = stage_receipt(folder, pre, arm, "search", report_file)
        packet = read(report_file)
        search = search_packet(packet)
        marker = [line for line in native_lines(log) if line.startswith("PREFIX_SEARCH ")]
        need(marker == [f"PREFIX_SEARCH {search['status']}"], "experimental search terminal marker differs")
        fields(receipt, {"exit": SEARCH_STATUS[search["status"]]}, "experimental search exit")
        search.update({key: packet[key] for key in ("depth_rows", "search_simulations", "candidate_simulations",
                                                     "root_replays", "exact_replays")})
        search.update(report_sha256=digest(report_file), log_sha256=digest(log))
        proof = None
        if search["status"] == "provisional_win":
            proof = transfer_proof(proof_file, packet, report_file)
            search["proof_sha256"] = digest(proof_file)
        else:
            need(not proof_file.exists(), "experimental search without provisional win has replay proof")
    complete = {"search": search, "native": {"search": receipt}, "fresh_replay": None,
                "independent_prefixes_completed": 0, "independent_prefixes_attempted": 0}
    if search["status"] in ("exhausted", "incomplete"):
        need(not (folder / "replay").exists(), "unexpected replay for search without a winning proof")
        return complete | {"status": search["status"]}
    replay_log = folder / "replay" / "replay.log"
    try:
        replay_receipt = stage_receipt(folder, pre, arm, "replay", proof_file)
        exact = replay_packet(replay_log, proof["shots"])
    except ERRORS as error:
        if not permit_incomplete:
            raise
        return complete | {"status": "incomplete", "fresh_replay_error": str(error),
                           "independent_prefixes_completed": None, "independent_prefixes_attempted": None}
    counts = exact["record"]["removed"]
    complete["native"]["replay"] = replay_receipt
    result = complete | {
        "status": "qualified" if exact["outcome"] == "qualified_win" else "nonqualifying",
        "fresh_replay": exact | {"proof_sha256": digest(proof_file), "log_sha256": digest(replay_log)},
        "independent_prefixes_completed": len(counts),
        "independent_prefixes_attempted": len(counts) + int("unfired_prefix" in exact["record"]),
    }
    if arm == "prefix":
        result["provisional_vs_fresh"] = differences(search["counts"], counts)
    return result


def verify_inventory(run, terminal):
    observed = {path.relative_to(run).as_posix(): digest(path)
                for path in run.rglob("*") if path.is_file() and path != run / "terminal.json"}
    need(all(not path.is_symlink() for path in run.rglob("*")), "archive contains a linked artifact")
    fields(terminal, {"artifact_sha256": observed}, "sealed terminal")
    return observed


def restoration(folder, run, pre, arm, row, mirror_count):
    expected = {"status": "complete", "fixture_absent": True, "shadow_absent": True, "user_data_removed": True,
                "overlays_absent": True, "quiet": True, "private_files_verified": mirror_count}
    fields(row, {"cleanup": expected}, f"{arm} restoration")
    need(read(folder / "cleanup.json") == expected and mirror_count > 0, "private project restoration differs")
    fields(read(folder / "fixture.json"), {
        "source": str(run / "fixture.input.json"), "path": f"{pre['sandbox']}/tests/gameplay/levels/level_{LEVEL}.json",
        "installed_sha256": FIXTURE_SHA, "previous_sha256": None, "restored": True,
    }, f"{arm} fixture restoration")
    if arm == "stock":
        need(not (folder / "overlays").exists(), "stock arm has experimental overlays")
        return
    for name, spec in pre["driver_files"].items():
        fields(read(folder / "overlays" / name / "fixture.json"), {
            "source": spec["source"], "path": f"{pre['sandbox']}/{spec['resource']}",
            "installed_sha256": spec["sha256"], "previous_sha256": None, "restored": True,
        }, "experimental overlay restoration")
    clean = read(folder / "overlays" / "cleanup.json")
    fields(clean, {"owned_resources_absent": True}, "overlay cleanup")
    sidecar = clean["owned_uid_files_removed"]
    need(isinstance(sidecar, dict) and set(sidecar) <= {f"{name}.uid" for name in DRIVERS}
         and all(isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) for value in sidecar.values()),
         "overlay UID records differ")


def wrapper_route_criteria(record, aim_count):
    counts = record["removed"]
    base = route_checks(counts) if counts else {"depth": 0, "opening_pass": False, "within_window": False,
                                               "progress_pass": False, "nondecreasing": True, "qualified": False}
    checks = {name: base[name] for name in ("depth", "opening_pass", "within_window", "progress_pass", "nondecreasing")}
    crossing = next((index for index, value in enumerate(counts, 1) if value >= REQUIRED), None)
    all_fired, won, goal_last = ("unfired_prefix" not in record), record["won"], (crossing == aim_count)
    return checks | {"all_fired": all_fired, "strict_win": won, "goal_first_on_last": goal_last,
                     "first_crossing": crossing, "qualified": base["qualified"] and all_fired and won}


def authenticate_arm_summary(row, observed, arm):
    fields(row, {"status": observed["status"], "native": observed["native"]}, f"{arm} terminal")
    need("error" not in row, f"{arm} completed with a native error")
    search = observed["search"]
    if arm == "stock":
        fields(row["search"], {"status": search["status"], "proof_sha256": search["proof_sha256"],
                               "search_simulations": search["search_simulations"], "shots_used": search["search_shots_used"],
                               "aim_count": len(search["aim_f32_be_hex"]), "search_removed": search["search_removed"],
                               "simulation_breakdown": "not_reported_by_stock_driver"}, "stock search summary")
    else:
        frozen = {key: search[key] for key in ("status", "candidate_simulations", "exact_replays", "root_replays",
                                               "search_simulations", "report_sha256")}
        frozen["prefix_counts"] = search["counts"]
        if "proof_sha256" in search:
            frozen["proof_sha256"] = search["proof_sha256"]
        fields(row, {"search": frozen}, "experimental search summary")
    fresh = observed["fresh_replay"]
    if fresh is None:
        need("replay" not in row, "exhausted arm claims independent replay")
        return
    raw_record = fresh["record"]
    counts = search["counts"] if arm == "prefix" else None
    match = raw_record["removed"] == counts if arm == "prefix" else None
    criteria = wrapper_route_criteria(raw_record, len(search["aim_f32_be_hex"]))
    fields(row["replay"], {
        "native": raw_record, "qualified": observed["status"] == "qualified",
        "criteria": criteria, "proof_sha256": fresh["proof_sha256"],
        "completed_prefixes": observed["independent_prefixes_completed"],
        "unfired_prefix_reported": fresh["outcome"] == "early_terminal",
        "provisional_prefix_counts": counts, "prefix_counts_match_provisional": match,
    }, f"{arm} independent replay summary")


def expected_artifacts(arms):
    paths = {"preflight.json", "fixture.input.json"}
    for arm, observed in arms.items():
        paths.update(f"{arm}/{name}" for name in ("fixture.json", "cleanup.json", "search/search.log",
                                                     "search/search.native.json"))
        if arm == "prefix":
            paths.update(f"{arm}/overlays/{name}/fixture.json" for name in DRIVERS)
            paths.update(f"{arm}/{name}" for name in ("overlays/cleanup.json", "search/report.json"))
        if arm == "stock" or observed["fresh_replay"] is not None:
            paths.add(f"{arm}/search/solution_{LEVEL}.json")
        if observed["fresh_replay"] is not None:
            paths.update(f"{arm}/replay/{name}" for name in ("replay.log", "replay.native.json"))
    return paths


def audit(run):
    terminal_file = run / "terminal.json"
    terminal = read(terminal_file)
    artifacts = verify_inventory(run, terminal)
    pre = read(run / "preflight.json")
    fields(terminal, {"preflight": pre, "fixed_denominator": 1}, "sealed terminal preflight")
    need(set(terminal["arms"]) == set(ARMS), "terminal arm denominator differs")
    result = {"seed": SEED, "level": LEVEL, "terminal_sha256": digest(terminal_file), "artifact_count": len(artifacts)}
    status = terminal["status"]
    need(status in ("complete", "incomplete"), "unsupported matched-study status")
    fixture = run / "fixture.input.json"
    if not fixture.is_file():
        need(status == "incomplete" and all(arm["status"] == "blocked" for arm in terminal["arms"].values()),
             "an attempted arm lacks the frozen fixture archive")
        # A pre-arm operational failure can still bind the immutable calibration declaration.
        fixture = Path(pre["fixture_source"])
    historical = check_preflight(pre, fixture)
    arms = {}
    for arm in ARMS:
        row = terminal["arms"][arm]
        folder = run / arm
        if row["status"] == "blocked":
            need(not folder.exists() and isinstance(row.get("reason"), str) and row["reason"], "blocked arm has outputs")
            arms[arm] = {"status": "blocked", "reason": row["reason"]}
            continue
        if row["status"] == "incomplete":
            need(status == "incomplete" and ("error" in row or row.get("cleanup", {}).get("status") == "incomplete"),
                 "incomplete arm has no diagnostic")
            partial = {"error": row.get("error", row.get("cleanup", {}).get("error"))}
            for name, receipt in row["native"].items():
                need(name in ("search", "replay") and read(folder / name / f"{name}.native.json") == receipt,
                     "partial native receipt differs")
            try:
                partial.update(independent_arm(folder, pre, arm, permit_incomplete=True))
            except ERRORS as error:
                partial["partial_readback"] = str(error)
            arms[arm] = partial | {"status": "incomplete"}
            continue
        mirror_count = terminal["private_files_verified"]
        need(type(mirror_count) is int and mirror_count > 0, "invalid restored private file count")
        restoration(folder, run, pre, arm, row, mirror_count)
        observed = independent_arm(folder, pre, arm)
        authenticate_arm_summary(row, observed, arm)
        arms[arm] = observed
    matched = compare_arms(*(arms[arm] for arm in ARMS))
    expected_status = "incomplete" if matched["pair_outcome"] == "incomplete" else "complete"
    fields(terminal, {"status": expected_status, "exit": 0 if expected_status == "complete" else 2,
                      "pair_outcome": matched["pair_outcome"]}, "verified pair verdict")
    if terminal["arms"]["stock"].get("cleanup", {}).get("status") != "complete":
        need(arms["prefix"]["status"] == "blocked", "prefix started without successful stock restoration")
    if status == "complete":
        need("error" not in terminal and set(artifacts) == expected_artifacts(arms),
             "completed pair lists an error or unexpected artifacts")
    return result | matched | {"status": status, "arms": arms, "historical_context": historical}


ERRORS = (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, OverflowError, StopIteration,
          struct.error, subprocess.SubprocessError)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = audit(args.run_dir.resolve())
    except ERRORS as error:
        result = {"status": "incomplete", "pair_outcome": "incomplete", "pair_denominator": 1,
                  "primary_success": None, "error": str(error)}
    print(json.dumps(result, indent=2, sort_keys=True))
    return 2 if result["status"] == "incomplete" else 0


if __name__ == "__main__":
    sys.exit(main())


