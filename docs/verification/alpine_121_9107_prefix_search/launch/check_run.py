"""Audit the fixed Alpine 121/9107 prefix-aware search and its fresh stock replay."""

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
PLAN = WORK / "98-prefix-plan"
RUNNER = WORK / "98-prefix-runner"
SEED, LEVEL, REQUIRED, SUPPLY, CAP = 121, 9107, 8, 9, 7
TARGET = 6
WINDOW = [5, 7]
FIXTURE_SHA = "e478262f9331926a8f26b66ebb1fa97e120bcb19b3063280ca87b79cf7468e62"
SOURCE = "c9b6a33ae7e914bc146d5567c4a278d21b0441a1"
ENGINE_VERSION = "4.6.stable.official.89cea1439"
ENGINE_SHA = "9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898"
FREEZE_SHA = "b7a9819d8ac151eedd6a9e802044efe779ea5dc6b33fbc14af226d063486667b"
PLAN_SHA = "23663b76ee3eb717fca1a3193e9c9731e65fcca9ff5e013ee567d9b4e5d97187"
COMMAND_SHA = "d46cd03b39e02cafbaf546c5e42376c4354b35fb68bd34fdb0ad2e0ea6a92a5a"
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
    need(all(before <= after for before, after in zip(counts, counts[1:])),
         "prefix removal counts decline")


def route_checks(counts):
    validate_counts(counts)
    need(counts and counts[-1] >= REQUIRED and all(value < REQUIRED for value in counts[:-1]),
         "winning route does not first reach the fixture goal on its final aim")
    from_zero = [0, *counts]
    depth = len(counts)
    qualified = {
        "depth": depth,
        "first_shot_removals": counts[0],
        "within_window": WINDOW[0] <= depth <= WINDOW[1],
        "opening_pass": 100 * counts[0] <= 65 * REQUIRED,
        "progress_pass": not any(before == middle == after
                                 for before, middle, after in zip(from_zero, from_zero[1:], from_zero[2:])),
    }
    qualified["qualified"] = qualified["within_window"] and qualified["opening_pass"] and qualified["progress_pass"]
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


def check_preflight(pre, fixture):
    frozen = manifest(PLAN / "freeze.sha256", PLAN, FREEZE_SHA)
    evidence = manifest(PLAN / "evidence.sha256", PLAN)
    source = manifest(PLAN / "source.sha256", REPO)
    launch_manifest = RUNNER / "launcher.sha256"
    launch = manifest(launch_manifest, RUNNER, pre["launcher_manifest_sha256"])
    plan_path = PLAN / "plan.json"
    commands_path = PLAN / "commands.json"
    plan = read(plan_path)
    engine = Path(plan["engine"]["path"])
    exact_replay = plan["replay"]["script"]
    fields(pre, {
        "revision": SOURCE, "freeze_sha256": FREEZE_SHA, "plan_sha256": PLAN_SHA,
        "commands_sha256": COMMAND_SHA, "command_templates": read(commands_path),
        "checker_sha256": digest(Path(__file__).resolve()), "scope": {"seed": SEED, "level": LEVEL},
        "fixture_source": plan["fixture"]["path"], "fixture_sha256": FIXTURE_SHA,
        "sandbox": "/tmp/ssbox/lead", "engine": str(engine), "engine_version": ENGINE_VERSION,
        "engine_sha256": ENGINE_SHA, "fixed_fps": 60, "campaign_index_sha256": source[REPO / "data/levels/index.json"],
        "stock_replay_sha256": source[REPO / exact_replay], "frozen_evidence_files": len(evidence),
        "controls": plan["controls"], "search": plan["search"], "replay": plan["replay"], "historical": plan["historical"],
    }, "preflight")
    need(frozen[plan_path] == PLAN_SHA and frozen[commands_path] == COMMAND_SHA
         and launch[Path(__file__).resolve()] == pre["checker_sha256"]
         and launch[PLAN / "freeze.sha256"] == FREEZE_SHA and evidence[engine] == ENGINE_SHA,
         "launcher, frozen plan or engine pin differs")
    need(set(pre["driver_files"]) == {"prefix_search.gd", "run_prefix_search.gd"}, "search overlay inventory differs")
    for name, row in pre["driver_files"].items():
        path = WORK / "98-prefix-search" / name
        fields(row, {"source": str(path), "sha256": launch[path], "resource": f"tools/verification/{name}"},
               "search overlay")
    need(all(sha256(git("show", f"{SOURCE}:{path.relative_to(REPO).as_posix()}")).hexdigest() == value
             for path, value in source.items()), "frozen source blobs differ from exact release")
    target_source = Path(pre["fixture_source"])
    need(digest(fixture) == frozen[target_source] == FIXTURE_SHA, "archived installed fixture differs")
    board = read(fixture)
    fields(board, {"id": LEVEL, "world": "alpine", "base_shots": 14}, "frozen fixture")
    fields(board["goal"], {"type": "remove_tagged", "required": REQUIRED}, "fixture goal")
    fields(board["stars"], {"three_star_max_shots": CAP}, "fixture shot cap")
    allowed = set(board["goal"]["product_ids"])
    targets = [row["id"] for row in board["products"] if row["product_id"] in allowed
               and row.get("counts_for_goal", True) and not row.get("protected", False)]
    need(len(board["products"]) == 37 and targets == plan["controls"]["target_ids"] and len(targets) == SUPPLY
         and not board.get("ball_sequence") and not board["platform"].get("turn_step_degrees"),
         "frozen fixture body roster or ordinary controls differ")
    historical = plan["historical"]
    need(not git("diff", "--name-only", historical["source_revision"], SOURCE, "--", *plan["historical_equal_paths"]),
         "historical comparator and frozen runtime differ")
    hproof, hlog, hstage = (Path(historical[key]["path"]) for key in ("proof", "log", "result"))
    prior = read(hproof)
    fields(prior, {"level": LEVEL, "required": REQUIRED, "three_star_max_shots": CAP,
                   "solved": True, "stars": 3, "shots_used": 4, "sims": 240, "hash": ""},
           "historical proof")
    baseline = replay_packet(hlog, prior["shots"])
    need(baseline["record"] == {"removed": [2, 5, 7, 8], "won": True}
         and baseline["outcome"] == "nonqualifying_win", "historical comparator replay differs")
    fields(read(hstage), {"beam": 3, "offsets": 1, "search_sims": 240, "proof_sha256": digest(hproof),
                          "replay": baseline["record"]}, "historical stage receipt")
    return baseline


def command_argv(pre, mode, destination):
    common = [pre["engine"], "--headless", "--path", pre["sandbox"], "--fixed-fps", str(pre["fixed_fps"]), "-s"]
    if mode == "search":
        return common + ["res://tools/verification/run_prefix_search.gd", "--", str(destination)]
    return common + ["res://" + pre["replay"]["script"], "--", str(LEVEL), str(destination)]


def stage_receipt(run, pre, mode, destination):
    folder = run / mode
    log = folder / f"{mode}.log"
    receipt = read(folder / f"{mode}.native.json")
    commands = read(PLAN / "commands.json")
    fields(receipt, {
        "stage": mode, "status": "completed", "argv": command_argv(pre, mode, destination),
        "environment": commands[mode]["environment"], "timeout_s": pre[mode]["timeout_s"],
        "fixture_sha256": FIXTURE_SHA, "fixture_sha256_before": FIXTURE_SHA, "fixture_sha256_after": FIXTURE_SHA,
        "log_sha256": digest(log), "cleared_environment": commands["clear_env_prefixes"] + commands["clear_env_names"],
        "quiet_before_native": True, "quiet_after_native": True, "user_data_removed": True,
    }, f"{mode} native receipt")
    locations = receipt["user_data_environment"]
    need(isinstance(locations, dict) and set(locations) == set(commands["xdg_keys"]),
         f"{mode} user data paths differ")
    directories = {Path(path).parent for path in locations.values()}
    need(len(directories) == 1, f"{mode} XDG paths do not share a private parent")
    home, = directories
    need(home.parent == folder and home.name.startswith(f".{mode}-userdata-") and not home.exists() and not home.is_symlink(),
         f"{mode} XDG path not private or restored")
    for key, path in locations.items():
        need(Path(path) == home / key.split("_")[1].lower(), f"{mode} user data path differs: {key}")
    if mode == "search":
        drivers = {name: row["sha256"] for name, row in pre["driver_files"].items()}
        fields(receipt, {"report_sha256": digest(destination), "driver_sha256_before": drivers,
                         "driver_sha256_after": drivers}, "search process inputs")
    else:
        proof_sha = digest(destination)
        fields(receipt, {"proof_sha256_before": proof_sha, "proof_sha256_after": proof_sha, "exit": 0},
               "replay process inputs")
    return receipt


def saved_search(run, pre):
    report_file = run / "search" / "report.json"
    receipt = stage_receipt(run, pre, "search", report_file)
    packet = read(report_file)
    search = search_packet(packet)
    log = run / "search" / "search.log"
    markers = [line for line in native_lines(log) if line.startswith("PREFIX_SEARCH ")]
    need(markers == [f"PREFIX_SEARCH {search['status']}"], "search terminal marker differs")
    fields(receipt, {"exit": SEARCH_STATUS[search["status"]]}, "search status")
    return packet, search


def proof_packet(path, packet, report_file):
    proof = read(path)
    fields(proof, {"schema": 1, "seed": SEED, "level": LEVEL, "fixture_sha256": FIXTURE_SHA,
                   "required": REQUIRED, "three_star_max_shots": CAP, "source_report_sha256": digest(report_file)},
           "saved proof")
    need(aim_bits(proof["shots"]) == aim_bits(packet["shots"]) and proof["shots"] == packet["shots"]
         and bool(proof["shots"]), "saved proof does not preserve exact aim sequence and lengths")
    return proof


def verify_inventory(run, terminal):
    terminal_file = run / "terminal.json"
    observed = {path.relative_to(run).as_posix(): digest(path)
                for path in run.rglob("*") if path.is_file() and path != terminal_file}
    need(all(not path.is_symlink() for path in run.rglob("*")), "archive contains a linked artifact")
    fields(terminal, {"artifact_sha256": observed}, "sealed terminal")
    return observed


def restoration(run, pre, terminal):
    cleanup = terminal["cleanup"]
    fields(cleanup, {"status": "complete", "fixture_absent": True, "shadow_absent": True, "user_data_removed": True,
                     "overlays_absent": True, "quiet": True}, "restoration")
    need(type(cleanup["private_files_verified"]) is int and cleanup["private_files_verified"] > 0,
         "private project verification omitted")
    fixture = run / "fixture.input.json"
    fields(read(run / "fixture.json"), {
        "source": str(fixture), "path": f"{pre['sandbox']}/tests/gameplay/levels/level_{LEVEL}.json",
        "installed_sha256": FIXTURE_SHA, "previous_sha256": None, "restored": True,
    }, "fixture restoration")
    for name, row in pre["driver_files"].items():
        fields(read(run / "overlays" / name / "fixture.json"), {
            "source": row["source"], "path": f"{pre['sandbox']}/{row['resource']}",
            "installed_sha256": row["sha256"], "previous_sha256": None, "restored": True,
        }, "overlay restoration")
    overlays = read(run / "overlays" / "cleanup.json")
    fields(overlays, {"owned_resources_absent": True}, "overlay cleanup")
    sidecars = overlays["owned_uid_files_removed"]
    need(isinstance(sidecars, dict)
         and set(sidecars) <= {name + ".uid" for name in pre["driver_files"]}
         and all(isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) for value in sidecars.values()),
         "unexpected overlay UID records")


def verify_exact_terminal(run, terminal, pre):
    packet, search = saved_search(run, pre)
    search_folder = run / "search"
    search_receipt = read(search_folder / "search.native.json")
    summary = {key: packet[key] for key in ("status", "prefix_counts", "candidate_simulations", "exact_replays",
                                            "root_replays", "search_simulations")}
    summary["report_sha256"] = digest(search_folder / "report.json")
    need(search["status"] != "incomplete", "incomplete search cannot support a completed study")
    proof_file = search_folder / f"solution_{LEVEL}.json"
    stages = {"search": search_receipt}
    result = {"search": search | {"depth_rows": packet["depth_rows"],
                                  "search_simulations": packet["search_simulations"],
                                  "search_report_sha256": summary["report_sha256"]}}
    if search["status"] == "exhausted":
        need(not proof_file.exists() and not (run / "replay").exists() and "replay" not in terminal,
             "an exhausted search unexpectedly has a proof or replay")
        status, code = "search_exhausted", 1
        result.update(fresh_replay=None, independent_prefixes_completed=0)
    else:
        proof = proof_packet(proof_file, packet, search_folder / "report.json")
        summary["proof_sha256"] = digest(proof_file)
        stages["replay"] = stage_receipt(run, pre, "replay", proof_file)
        log = run / "replay" / "replay.log"
        fresh = replay_packet(log, proof["shots"])
        winner = fresh["outcome"] == "qualified_win"
        counts = fresh["record"]["removed"]
        diff = differences(search["counts"], counts)
        fields(terminal["replay"], {
            "native": fresh["record"], "qualified": winner, "proof_sha256": summary["proof_sha256"],
            "prefix_counts_match_provisional": diff["counts_match"], "provisional_prefix_counts": search["counts"],
            "completed_prefixes": len(counts), "unfired_prefix_reported": fresh["outcome"] == "early_terminal",
        }, "fresh replay terminal")
        if fresh["checks"] is not None:
            criteria = {key: value for key, value in fresh["checks"].items() if key != "first_shot_removals"}
            fields(terminal["replay"], {"criteria": criteria}, "fresh route checks")
        status, code = ("verified_qualified_route", 0) if winner else ("provisional_replay_nonqualifying", 1)
        result.update(fresh_replay=fresh | {"proof_sha256": summary["proof_sha256"], "log_sha256": digest(log)},
                      independent_prefixes_completed=len(counts), provisional_vs_fresh=diff)
    fields(terminal, {"status": status, "exit": code, "native": stages, "search": summary}, "terminal outcome")
    result["primary_success"] = code == 0
    result["status"] = status
    return result


def audit(run):
    terminal_file = run / "terminal.json"
    terminal = read(terminal_file)
    artifacts = verify_inventory(run, terminal)
    base = {"terminal_sha256": digest(terminal_file), "artifact_count": len(artifacts), "seed": SEED, "level": LEVEL}
    pre = read(run / "preflight.json")
    fields(terminal, {"preflight": pre}, "terminal preflight")
    if terminal["status"] == "incomplete":
        need(terminal["exit"] == 2 and isinstance(terminal.get("error"), str) and terminal["error"],
             "incomplete terminal has no diagnostic")
        result = base | {"status": "incomplete", "error": terminal["error"], "primary_success": None}
        try:
            historical = check_preflight(pre, run / "fixture.input.json")
            packet, search = saved_search(run, pre)
            result.update(search=search | {"depth_rows": packet["depth_rows"],
                                           "search_simulations": packet["search_simulations"]},
                          historical_comparator=historical)
        except ERRORS as error:
            result["partial_readback"] = str(error)
        return result
    historical = check_preflight(pre, run / "fixture.input.json")
    restoration(run, pre, terminal)
    result = verify_exact_terminal(run, terminal, pre)
    expected_artifacts = {"preflight.json", "fixture.input.json", "fixture.json", "overlays/cleanup.json",
                          "search/search.log", "search/search.native.json", "search/report.json"}
    expected_artifacts.update(f"overlays/{name}/fixture.json" for name in pre["driver_files"])
    if result["fresh_replay"] is not None:
        expected_artifacts.update({f"search/solution_{LEVEL}.json", "replay/replay.log", "replay/replay.native.json"})
    need(set(artifacts) == expected_artifacts, "completed study has unexpected or missing artifacts")
    need("error" not in terminal, "completed terminal retained an infrastructure error")
    return base | result | {"historical_comparator": historical | {"search_simulations": 240, "independent_prefixes": 4}}


ERRORS = (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, OverflowError,
          struct.error, subprocess.SubprocessError)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = audit(args.run_dir.resolve())
    except ERRORS as error:
        result = {"status": "incomplete", "error": str(error), "primary_success": None}
    print(json.dumps(result, indent=2, sort_keys=True))
    return 2 if result["status"] == "incomplete" else 0


if __name__ == "__main__":
    sys.exit(main())
