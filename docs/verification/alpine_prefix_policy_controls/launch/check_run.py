"""Read back the frozen two-fixture Alpine prefix-policy control comparison."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from math import ceil, isfinite
from pathlib import Path
import re
import struct
import subprocess
import sys


HERE = Path(__file__).resolve().parent
WORK = HERE.parent
REPO = WORK / "Snack-smash"
PLAN = WORK / "104-prefix-control-plan"
RUNNER = WORK / "104-prefix-control-runner"
FREEZE_SHA = "20aac12ded5b28dd9b6f007240068b63e9d4661f742605b74e4fc4664de000ce"
ORDER = ("110-9111-on", "110-9111-off", "111-9105-off", "111-9105-on")
PAIRS = ("110-9111", "111-9105")
SEARCH_SCRIPT = "tools/verification/run_ablation_prefix_solver.gd"
REPLAY_SCRIPT = "tools/gameplay/gen/replay_progress.gd"
SEARCH_EXITS = {"provisional_win": 0, "exhausted": 1, "incomplete": 2}
SHARED = {"invalid_native", "unfired", "loss", "non_three_star"}
POLICY = {"decreasing", "opening", "stall", "early_win"}
COST = ("root_replays", "candidate_simulations", "exact_replays", "search_simulations")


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
    need(type(result) is dict, "expected a JSON object")
    return result


def read(path):
    return decode(path.read_bytes())


def fields(actual, expected, message):
    for key, value in expected.items():
        seen = actual.get(key)
        need(type(seen) is type(value) and seen == value, f"{message}: {key} differs")


def integer(value, low=0):
    return type(value) is int and value >= low


def exact_aim(point):
    need(type(point) is list and len(point) == 3
         and all(type(value) in (float, int) and isfinite(value) for value in point),
         "aim must contain three finite numbers")
    data = struct.pack(">fff", *point)
    need(tuple(point) == struct.unpack(">fff", data), "aim does not preserve exact float32 values")
    return data.hex()


def aim_bits(aims, cap):
    need(type(aims) is list and len(aims) <= cap, "invalid aim list or cap")
    return [exact_aim(point) for point in aims]


def native_lines(path, version):
    lines = path.read_text().splitlines()
    banners = [line for line in lines if line.startswith("Godot Engine ")]
    need(banners == [f"Godot Engine v{version} - https://godotengine.org"], f"{path}: pinned Godot banner absent")
    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith(("SCRIPT ERROR:", "ERROR:", "Parse Error", "Replay failed:", "Replay stalled", "FATAL")):
            need(re.fullmatch(r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.", stripped)
                 is not None, f"{path}: native error: {line}")
    return lines


def check_counts(counts, controls):
    need(type(counts) is list and len(counts) <= controls["three_star_cap"] and
         all(integer(count) and count <= controls["counting_supply"] for count in counts),
         "prefix counts must be integers within fixture supply and shot cap")


def score(record, aim_count, controls, common):
    counts, q = record["removed"], controls["required"]
    check_counts(counts, controls)
    from_zero = [0, *counts]
    crossing = next((shot for shot, count in enumerate(counts, 1) if count >= q), None)
    all_fired = len(counts) == aim_count and "unfired_prefix" not in record
    low, high = common["window"]
    checks = {
        "depth": len(counts),
        "first_shot_removals": counts[0] if counts else None,
        "all_fired": all_fired,
        "strict_win": record["won"],
        "nondecreasing": all(before <= after for before, after in zip(counts, counts[1:])),
        "within_window": low <= len(counts) <= min(high, controls["three_star_cap"]),
        "opening_pass": bool(counts) and 100 * counts[0] <= common["opening_share_percent"] * q,
        "progress_pass": bool(counts) and not any(a == b == c for a, b, c in zip(from_zero, counts, counts[1:])),
        "first_crossing": crossing,
        "goal_first_on_last": crossing is not None and crossing == aim_count,
    }
    checks["qualified"] = all(checks[key] for key in ("all_fired", "strict_win", "nondecreasing", "within_window",
                                                      "opening_pass", "progress_pass", "goal_first_on_last"))
    return checks


def stock_replay(lines, aim_count, controls, common):
    records = [decode(line[7:]) for line in lines if line.startswith("REPLAY ")]
    need(len(records) == 1, "stock replay requires one terminal REPLAY record")
    record = records[0]
    need(set(record) in ({"removed", "won"}, {"removed", "won", "unfired_prefix"})
         and type(record["won"]) is bool and aim_count > 0, "malformed stock replay record")
    counts = record["removed"]
    check_counts(counts, controls)
    if "unfired_prefix" in record:
        unfired = record["unfired_prefix"]
        need(not record["won"] and integer(unfired, 1) and unfired == len(counts) + 1 <= aim_count,
             "invalid stock unfired-prefix marker")
        category = "early_terminal"
    else:
        need(len(counts) == aim_count, "stock replay does not account for every aim")
        if record["won"]:
            need(counts[-1] >= controls["required"], "claimed stock win finished below the fixture goal")
        category = "strict_win" if record["won"] else "unverified_route"
    checks = score(record, aim_count, controls, common)
    return record, checks, category


def divergence(provisional, observed):
    return {"counts_match": provisional == observed,
            "shared_prefix_differences": [{"shot": shot, "provisional": guessed, "fresh": actual}
                                          for shot, (guessed, actual) in enumerate(zip(provisional, observed), 1)
                                          if guessed != actual],
            "unobserved_provisional_suffix": provisional[len(observed):]}


def depth_accounting(packet, policy, cap, common):
    rows, status = packet["depth_rows"], packet["status"]
    need(type(rows) is list and len(rows) <= cap and (rows or status == "incomplete"),
         "invalid searched-depth ledger")
    parents = 1
    names = ("parents", "candidate_simulations", "predicted_eligible", "exact_replays", "exact_eligible", "retained")
    for depth, row in enumerate(rows, 1):
        complete = status != "incomplete" or depth < len(rows)
        need(type(row) is dict and integer(row["depth"], 1) and row["depth"] == depth
             and all(integer(row[name]) for name in names), "invalid or out-of-order depth row")
        need(0 < parents <= common["beam"] and row["parents"] == parents and row["retained"] <= common["beam"],
             f"beam parents or retention differ at depth {depth}")
        predicted = row["predicted_rejections"]
        exact = row["exact_rejections"]
        for reasons in (predicted, exact):
            need(type(reasons) is dict and reasons.keys() == SHARED | POLICY and all(map(integer, reasons.values())),
                 f"invalid rejection tally at depth {depth}")
            if policy == "off":
                need(not any(reasons[key] for key in POLICY), f"OFF pruned by a disabled guard at depth {depth}")
        predicted_total = row["predicted_eligible"] + sum(predicted.values())
        exact_total = row["exact_eligible"] + sum(exact.values())
        attempts = row["exact_replays"]
        uncharged_error = int(not complete and exact["invalid_native"] == 1 and exact_total == attempts + 1)
        need(attempts + uncharged_error <= min(common["exact_cap_per_depth"], row["predicted_eligible"])
             and row["retained"] <= row["exact_eligible"]
             and predicted_total <= row["candidate_simulations"] <= common["candidate_cap_per_parent"] * parents
             and exact_total <= attempts + uncharged_error, f"charged search tally does not reconcile at depth {depth}")
        if complete:
            win = status == "provisional_win" and depth == len(rows)
            need(predicted_total == row["candidate_simulations"] and exact_total == attempts
                 and row["exact_eligible"] == row["retained"] + int(win)
                 and not predicted["invalid_native"] and not exact["invalid_native"],
                 f"completed search row has unaccounted work at depth {depth}")
        parents = row["retained"]
    if status == "exhausted":
        need(len(rows) == cap or parents == 0, "search claims exhaustion while an in-budget retained beam remains")
    root = packet["root_replays"]
    need(type(root) is int and (root == 1 or (root == 0 and status == "incomplete" and not rows)),
         "root replay accounting differs")
    expected = {key: sum(row[key] for row in rows) for key in COST[1:3]}
    fields(packet, expected | {"search_simulations": root + sum(expected.values())}, "search accounting")


def search_packet(packet, row, policy, common):
    controls = row["controls"]
    cap = min(controls["three_star_cap"], common["window"][1])
    fields(packet, {"level": row["level"], "fixture_sha256": row["fixture"]["sha256"], "prefix_policy": policy,
                    "required": controls["required"], "counting_supply": controls["counting_supply"],
                    "goal_type": controls["goal_type"], "three_star_max_shots": controls["three_star_cap"],
                    "target_depth": common["target_depth"], "target_window": common["window"], "mode": "full",
                    "hud": False, "beam": common["beam"], "offsets": common["offsets"], "batch_size": common["batch_size"],
                    "opening_share_limit": common["opening_share_percent"] / 100,
                    "max_consecutive_stalls": common["max_consecutive_stalls"]}, "search control")
    status = packet["status"]
    need(status in SEARCH_EXITS, "unknown search disposition")
    depth_accounting(packet, policy, cap, common)
    bits = aim_bits(packet["shots"], cap)
    counts = packet["prefix_counts"]
    check_counts(counts, controls)
    if status == "provisional_win":
        need(len(packet["depth_rows"]) == len(bits) == len(counts) and bool(bits)
             and counts[-1] >= controls["required"], "provisional route has inconsistent shape or final goal")
        checks = score({"removed": counts, "won": True}, len(bits), controls, common)
        need(policy == "off" or checks["qualified"], "ON provisional route violates frozen search policy")
    else:
        need(not bits and not counts, "search without a provisional win emitted a proof route")
        checks = None
    if status == "incomplete":
        need(type(packet.get("error")) is str and packet["error"], "incomplete report lacks diagnostic")
    return dict(status=status, counts=counts, checks=checks, aim_f32_be_hex=bits) | {k: packet[k] for k in COST}


def slot_summary(mode_rows):
    result = {}
    for board in PAIRS:
        on, off = (mode_rows[f"{board}-{mode}"]["status"] for mode in ("on", "off"))
        if any(state in ("incomplete", "blocked") for state in (on, off)):
            result[board] = "incomplete"
        elif on == off == "qualified":
            result[board] = "both"
        elif on == "qualified":
            result[board] = "only_on"
        elif off == "qualified":
            result[board] = "only_off"
        else:
            result[board] = "neither"
    return result


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", "-C", REPO, *args])


def plan_source(ref):
    need(ref["location"] == "git", "all historical evidence must be pinned in Git")
    raw = git("show", f"{ref['revision']}:{ref['path']}")
    need(sha256(raw).hexdigest() == ref["sha256"], f"frozen source differs: {ref['path']}")
    return raw


def verify_manifest(path, root, expected):
    need(digest(path) == expected, f"manifest digest differs: {path}")
    checked = {}
    for line in path.read_text().splitlines():
        sha, name = line.split(maxsplit=1)
        source = (root / name).resolve()
        need(source.is_relative_to(WORK) and source not in checked and digest(source) == sha,
             f"manifest entry differs: {name}")
        checked[source] = sha
    return checked


def refs(node):
    if type(node) is dict:
        if "location" in node:
            yield node
        else:
            for value in node.values():
                yield from refs(value)
    elif type(node) is list:
        for value in node:
            yield from refs(value)


def load_plan():
    pins = verify_manifest(PLAN / "freeze.sha256", PLAN, FREEZE_SHA)
    need(set(pins) == {PLAN / "plan.json", PLAN / "method.md"}, "unexpected scientific freeze membership")
    plan = read(PLAN / "plan.json")
    common = plan["common"]
    cohort = plan["cohort"]
    need(["-".join(map(str, slot)) for slot in plan["order"]] == list(ORDER)
         and cohort["paired_fixture_denominator"] == cohort["selection_denominator"] == 2
         and cohort["prior_matrix_denominator"] == 4 and cohort["prior_102_selected_excluded"] == [[105, 9103], [109, 9105]]
         and cohort["selection_negatives"] == [],
         "frozen order or denominator differs")
    source_refs = list(refs(plan))
    need(len(source_refs) == 46 and all(ref["revision"] == plan["source"]["merged_base_at_freeze"]
                                       for ref in source_refs), "frozen Git anchor inventory differs")
    blobs = {ref["path"]: plan_source(ref) for ref in source_refs}
    catalog = {row["id"]: row for row in decode(blobs["data/products.json"])["products"]}
    prior = decode(blobs[plan["prior_102_context"]["plan"]["path"]])
    need(prior["cohort"]["selection_negatives"] == cohort["eligible_slots"]
         and prior["cohort"]["eligible_slots"] == cohort["prior_102_selected_excluded"],
         "new cohort does not match the previous plan's exact exclusions")
    prior_negative = {(item["seed"], item["level"]): item for item in prior["cohort"]["inventory"]
                      if not item["selected"]}
    pinned = {}
    for row in cohort["inventory"]:
        seed, level = row["seed"], row["level"]
        board = f"{seed}-{level}"
        controls = row["controls"]
        fixture = decode(blobs[row["fixture"]["path"]])
        fields(fixture, {"id": level, "base_shots": controls["base_shots"]}, "frozen fixture")
        fields(fixture["stars"], {"three_star_max_shots": controls["three_star_cap"]}, "frozen cap")
        fields(fixture["goal"], {"type": controls["goal_type"]}, "frozen goal")
        need(len(fixture["products"]) == controls["object_count"], "frozen fixture object count differs")
        items = fixture["products"]
        need(not fixture.get("ball_sequence") and not fixture["platform"].get("turn_step_degrees")
             and not any(item.get("protected", False) for item in items), "frozen fixture is not ordinary")
        goal = fixture["goal"]
        product_ids, tags = set(goal.get("product_ids", [])), set(goal.get("tags", []))
        effective = [item["id"] for item in items if item.get("counts_for_goal", True) and
                     (controls["goal_type"] != "remove_tagged" or
                      ((product_ids or tags) and (not product_ids or item["product_id"] in product_ids)
                       and tags <= set(catalog[item["product_id"]]["tags"])))]
        need(effective == controls["effective_target_ids"] and len(set(effective)) == controls["counting_supply"],
             "effective target roster differs")
        if controls["goal_type"] == "remove_percent":
            supplied = controls["counting_supply"]
            need(ceil(supplied * min(100, max(0, fixture["goal"]["percent"])) / 100) == controls["required"],
                 "effective percentage goal differs")
        else:
            need(fixture["goal"]["required"] == controls["required"], "effective tagged goal differs")
        past = row["historical_matrix_3x1"]
        older = prior_negative[seed, level]
        need(row["fixture"]["sha256"] == older["fixture"]["sha256"] and controls == older["controls"]
             and all(past[key]["sha256"] == older["historical_matrix_3x1"][key]["sha256"]
                     for key in ("proof", "result", "search_log", "replay_log")),
             "control case changed since prior selection")
        proof = decode(blobs[past["proof"]["path"]])
        result = decode(blobs[past["result"]["path"]])
        lines = blobs[past["replay_log"]["path"]].decode().splitlines()
        record, checks, category = stock_replay(lines, len(proof["shots"]), controls, common)
        need(category == "strict_win" and record == past["result_record"] == result["replay"]
             and past["shooting_depth"] == checks["depth"] and past["search_simulations"] == result["search_sims"]
             and aim_bits(proof["shots"], controls["three_star_cap"]) == past["ordered_aim_f32_be_hex"],
             "historical 3x1 comparator differs")
        need(row["selected"] is True and checks["qualified"] and checks["depth"] == common["window"][0],
             "known control fails historical in-window criteria")
        pinned[board] = row
    need(list(pinned) == list(PAIRS), "cohort membership differs")
    return plan, pinned


def verify_inventory(run, terminal):
    paths = list(run.rglob("*"))
    need(all(not p.is_symlink() and (p.is_dir() or p.is_file()) for p in paths), "archive contains a linked or special artifact")
    computed = {p.relative_to(run).as_posix(): digest(p) for p in paths if p.is_file() and p != run / "terminal.json"}
    fields(terminal, {"artifact_sha256": computed}, "sealed terminal")
    return computed


def phase_argv(pre, case, policy, stage, path, common):
    common_argv = [pre["engine"], "--headless", "--path", pre["sandbox"],
                   "--fixed-fps", str(common["fixed_fps"]), "-s"]
    if stage == "replay":
        return common_argv + [f"res://{REPLAY_SCRIPT}", "--", str(case["level"]), str(path)]
    return common_argv + [f"res://{SEARCH_SCRIPT}", "--", str(case["level"]), str(common["target_depth"]),
                          case["fixture"]["sha256"], str(path), policy]


def full_receipt(folder, pre, case, slot, stage, dest, common):
    stage_dir = folder / stage
    log = stage_dir / f"{stage}.log"
    x = read(stage_dir / f"{stage}.native.json")
    sha = case["fixture"]["sha256"]
    policy = slot.rsplit("-", 1)[-1]
    fields(x, {"arm": slot, "stage": stage, "status": "completed",
               "prefix_policy": policy, "argv": phase_argv(pre, case, policy, stage, dest, common),
               "environment": {} if stage == "search" else {"SOLVE_REAL": "1"},
               "timeout_s": common[f"{stage}_timeout_s"], "fixture_sha256": sha,
               "fixture_sha256_before": sha, "fixture_sha256_after": sha,
               "log_sha256": digest(log), "quiet_before_native": True, "quiet_after_native": True,
               "user_data_removed": True, "cleared_environment": ["SOLVE_", "LAB_", "SS_", "UI_", "SNACK_", "GODOT_", "PROFILE_LEFT"]},
           f"{slot} {stage} receipt")
    need(type(x["wall_s"]) in (int, float) and isfinite(x["wall_s"]) and x["wall_s"] >= 0,
         f"{slot} {stage}: invalid wall clock measurement")
    paths = x["user_data_environment"]
    need(type(paths) is dict and paths.keys() == {"XDG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME"},
         "private user-data environment differs")
    parents = {Path(path).parent for path in paths.values()}
    need(len(parents) == 1, "XDG paths do not share one private parent")
    home, = parents
    need(home.parent == stage_dir and home.name.startswith(f".{stage}-userdata-")
         and not home.exists() and not home.is_symlink()
         and all(Path(path) == home / key.split("_")[1].lower() for key, path in paths.items()),
         "XDG paths are not isolated or restored")
    if stage == "replay":
        fields(x, {"proof_sha256_before": digest(dest), "proof_sha256_after": digest(dest), "exit": 0}, "stock replay inputs")
    else:
        drivers = {name: row["sha256"] for name, row in pre["driver_files"].items()}
        fields(x, {"report_sha256": digest(dest), "driver_sha256_before": drivers,
                   "driver_sha256_after": drivers}, "search overlay")
    return x, native_lines(log, pre["engine_version"])


def proof_packet(path, report_path, search, case):
    proof = read(path)
    c = case["controls"]
    fields(proof, {"schema": 1, "seed": case["seed"], "level": case["level"],
                   "fixture_sha256": case["fixture"]["sha256"], "required": c["required"],
                   "three_star_max_shots": c["three_star_cap"],
                   "source_report_sha256": digest(report_path)}, "provisional proof")
    need(aim_bits(proof["shots"], c["three_star_cap"]) == search["aim_f32_be_hex"],
         "proof exact float32 order differs from native report")
    return digest(path)


def observe_arm(folder, pre, case, slot, common):
    policy = slot.rsplit("-", 1)[-1]
    path = folder / "search" / "report.json"
    native, lines = full_receipt(folder, pre, case, slot, "search", path, common)
    result = search_packet(read(path), case, policy, common)
    need(native["exit"] == SEARCH_EXITS[result["status"]] and type(native["exit"]) is int
         and [s for s in lines if s.startswith("PREFIX_SEARCH ")] == [f"PREFIX_SEARCH {result['status']}"],
         f"{slot}: search marker, report and native exit disagree")
    result["report_sha256"] = digest(path)
    proof = path.parent / f"solution_{case['level']}.json"
    out = {"status": result["status"], "native": {"search": native}, "search": result, "fresh_replay": None}
    if result["status"] != "provisional_win":
        need(not proof.exists() and not (folder / "replay").exists(), f"{slot}: replay or proof despite a nonwinning search")
        return out
    proof_sha = proof_packet(proof, path, result, case)
    result["proof_sha256"] = proof_sha
    replay, raw = full_receipt(folder, pre, case, slot, "replay", proof, common)
    record, checks, outcome = stock_replay(raw, len(result["aim_f32_be_hex"]), case["controls"], common)
    out["native"]["replay"] = replay
    out["status"] = "qualified" if checks["qualified"] else "nonqualifying"
    out["fresh_replay"] = {"outcome": outcome, "record": record, "checks": checks, "proof_sha256": proof_sha,
                          "completed_prefixes": len(record["removed"]),
                          "attempted_prefixes": len(record["removed"]) + int("unfired_prefix" in record),
                          "divergence": divergence(result["counts"], record["removed"])}
    return out


def restore_arm(folder, run, pre, case, sealed, mirror_count):
    cleanup = read(folder / "cleanup.json")
    fields(sealed, {"cleanup": cleanup}, "terminal arm")
    if cleanup["status"] != "complete":
        return False
    fields(cleanup, {"fixture_absent": True, "shadow_absent": True, "user_data_removed": True,
                     "overlays_absent": True, "quiet": True,
                     "private_files_verified": mirror_count}, "private restoration")
    if not (folder / "fixture.json").is_file():
        need(sealed["status"] == "incomplete" and not sealed["native"], "missing fixture installer receipt")
        return True
    fixture = run / "fixtures" / f"{case['seed']}-{case['level']}.json"
    fields(read(folder / "fixture.json"), {
        "source": str(fixture), "path": f"{pre['sandbox']}/tests/gameplay/levels/level_{case['level']}.json",
        "installed_sha256": case["fixture"]["sha256"], "previous_sha256": None, "restored": True,
    }, "fixture restoration")
    if not (folder / "overlays").is_dir():
        need(sealed["status"] == "incomplete" and not sealed["native"], "missing search overlay receipt")
        return True
    for name, driver in pre["driver_files"].items():
        sidecar = folder / "overlays" / name / "fixture.json"
        if not sidecar.is_file():
            need(sealed["status"] == "incomplete" and not sealed["native"], "missing driver installer receipt")
            continue
        fields(read(folder / "overlays" / name / "fixture.json"), {
            "source": driver["source"], "path": f"{pre['sandbox']}/{driver['resource']}",
            "installed_sha256": driver["sha256"], "previous_sha256": None, "restored": True,
        }, "overlay restoration")
    overlays = read(folder / "overlays" / "cleanup.json")
    fields(overlays, {"owned_resources_absent": True}, "overlay cleanup")
    removed = overlays["owned_uid_files_removed"]
    need(type(removed) is dict and removed.keys() <= {f"{name}.uid" for name in pre["driver_files"]}
         and all(type(value) is str and re.fullmatch(r"[a-f0-9]{64}", value) for value in removed.values()),
         "overlay UID records differ")
    return True


def completed_summary(sealed, observed):
    fields(sealed, {"status": observed["status"], "native": observed["native"]}, "terminal arm")
    need("error" not in sealed, "completed arm has an error")
    search = observed["search"]
    expected = {key: search[key] for key in ("status", "report_sha256", *COST)}
    expected["prefix_counts"] = search["counts"]
    if "proof_sha256" in search:
        expected["proof_sha256"] = search["proof_sha256"]
    fields(sealed, {"search": expected}, "terminal search projection")
    fresh = observed["fresh_replay"]
    if fresh is None:
        need("replay" not in sealed, "exhausted arm reports a replay")
        return
    record = fresh["record"]
    checks = fresh["checks"]
    outcome = fresh["outcome"]
    if outcome == "strict_win":
        outcome = "verified_win" if checks["qualified"] else "nonqualifying_win"
    fields(sealed["replay"], {
        "native": record, "outcome": outcome, "qualified": observed["status"] == "qualified",
        "criteria": checks, "proof_sha256": fresh["proof_sha256"],
        "completed_prefixes": fresh["completed_prefixes"],
        "unfired_prefix_reported": fresh["outcome"] == "early_terminal",
        "provisional_prefix_counts": search["counts"],
        "prefix_counts_match_provisional": fresh["divergence"]["counts_match"],
        "differing_shared_prefixes": [item["shot"] for item in fresh["divergence"]["shared_prefix_differences"]],
    }, "terminal replay projection")


def preflight_receipt(pre, plan, cases, manifest_override):
    source = plan["source"]
    common = plan["common"]
    candidate = source["reviewed_101_candidate"]
    revision = pre["revision"]
    need(type(revision) is str and re.fullmatch(r"[a-f0-9]{40}", revision), "launch revision invalid")
    reviewed_tree = source["reviewed_candidate_tree"]
    canonical = source["canonical_101_runtime_revision"]
    anchor = source["merged_base_at_freeze"]
    actual_tree = git("rev-parse", f"{revision}^{{tree}}").decode().strip()
    need(reviewed_tree == source["canonical_101_runtime_tree"]
         == git("rev-parse", f"{canonical}^{{tree}}").decode().strip()
         and git("rev-parse", f"{anchor}^{{tree}}").decode().strip() == source["merged_base_tree"],
         "reviewed #101 runtime or #102 merged anchor changed")
    git("merge-base", "--is-ancestor", canonical, anchor)
    git("merge-base", "--is-ancestor", anchor, revision)
    expected_source = {item["path"]: item["sha256"] for item in source["anchor_blobs"]}
    need(not git("diff", "--name-only", canonical, revision, "--", *source["protect"], *expected_source),
         "actual launch revision changed protected source")
    for name, digest_expected in expected_source.items():
        need(sha256(git("show", f"{revision}:{name}")).hexdigest() == digest_expected,
             f"actual launch source differs: {name}")
    need(not git("diff", "--name-only", canonical, anchor, "--", ".", ":!docs"),
         "merged #102 changed the measured runtime outside documents")
    non_docs = sorted(git("diff", "--name-only", anchor, revision, "--", ".", ":!docs").decode().splitlines())
    need(set(non_docs) <= set(source["launch_allowed_non_docs_paths"]), "unexpected non-doc launch changes")
    manifest = RUNNER / "launcher.sha256"
    expected_manifest = manifest_override or pre["launcher_manifest_sha256"]
    pins = verify_manifest(manifest, RUNNER, expected_manifest)
    scripts = REPO / "docs/verification/alpine_prefix_policy_ablation/launch"
    drivers = {
        name: {"source": str(REPO / spec["path"]), "sha256": spec["sha256"], "resource": spec["resource"]}
        for name, spec in plan["driver_files"].items()
    }
    need(all(pins[Path(spec["source"])] == spec["sha256"] for spec in drivers.values()),
         "launch overlay bytes differ from #102 archived drivers")
    core = [scripts / name for name in ("run-ablation.py", "run-stock.py", "run-full.py")]
    need(set(pins) == {HERE / "check_run.py", PLAN / "freeze.sha256", RUNNER / "run-controls.py",
                       *core, *(scripts / name for name in drivers)}, "launcher manifest membership differs")
    for path in core:
        need(pins[path] == sha256(git("show", f"{anchor}:{path.relative_to(REPO).as_posix()}")).hexdigest(),
             f"historical launcher helper differs: {path.name}")
    engine = WORK / "toolchain/bin/Godot_v4.6-stable_linux.x86_64"
    need(digest(engine) == plan["engine"]["sha256"], "pinned Godot executable digest differs")
    base_argv = ["<engine>", "--headless", "--path", "<sandbox>", "--fixed-fps", str(common["fixed_fps"]), "-s"]
    templates = {
        "search": {"argv": base_argv + [f"res://{SEARCH_SCRIPT}", "--", "<level>", str(common["target_depth"]),
                                       "<fixture-sha256>", "<report>", "<prefix-policy>"],
                   "environment": {}, "timeout_s": common["search_timeout_s"]},
        "replay": {"argv": base_argv + [f"res://{REPLAY_SCRIPT}", "--", "<level>", "<proof>"],
                   "environment": {"SOLVE_REAL": "1"}, "timeout_s": common["replay_timeout_s"]},
    }
    need(templates == plan["command_templates"], "frozen native command templates differ")
    fields(pre, {"tree": actual_tree,
                 "reviewed_101_candidate": candidate, "protected_paths": source["protect"],
                 "source_sha256": expected_source, "launcher_manifest_sha256": expected_manifest,
                 "freeze_sha256": FREEZE_SHA, "plan_sha256": digest(PLAN / "plan.json"),
                 "checker_sha256": pins[HERE / "check_run.py"],
                 "scope": {key: {k: row[k] for k in ("seed", "level", "fixture", "controls")}
                           for key, row in cases.items()},
                 "command_templates": templates, "order": list(ORDER), "fixed_denominator": 2,
                 "sandbox": "/tmp/ssbox/lead", "engine": str(engine), "engine_version": plan["engine"]["version"],
                 "engine_sha256": plan["engine"]["sha256"], "campaign_index_sha256": expected_source["data/levels/index.json"],
                 "driver_files": drivers, "common": plan["common"], "replay": plan["replay"]}, "preflight")
    fields(pre, {"frozen_evidence_files": len(list(refs(plan))),
                 "canonical_101_runtime_revision": canonical, "canonical_101_runtime_tree": reviewed_tree,
                 "merged_base_at_freeze": anchor, "merged_base_tree": source["merged_base_tree"],
                 "allowed_non_docs_changes": non_docs, "reuse_runner_sha256": pins[scripts / "run-ablation.py"]},
           "control launch scope")


def incomplete_arm(folder, pre, case, slot, common, sealed, restored):
    evidence = {}
    seen = sealed["native"]
    need(type(seen) is dict and seen.keys() <= {"search", "replay"} and
         ("replay" not in seen or "search" in seen), "invalid attempted native stages")
    need("error" in sealed or not restored, "operational incomplete arm has no diagnostic")
    for stage in ("search", "replay"):
        if stage not in seen:
            need(not (folder / stage).exists(), f"{slot}: unrecorded {stage} directory")
            continue
        row = read(folder / stage / f"{stage}.native.json")
        need(row == seen[stage], f"{slot}: terminal dropped attempted {stage} receipt")
        log = folder / stage / f"{stage}.log"
        fields(row, {"arm": slot, "stage": stage, "prefix_policy": slot.rsplit("-", 1)[-1],
                     "fixture_sha256": case["fixture"]["sha256"],
                     "log_sha256": digest(log) if log.is_file() else None,
                     "timeout_s": common[f"{stage}_timeout_s"]}, "attempted stage")
        need(row["status"] in ("incomplete", "completed"), "unknown attempted-stage disposition")
        if "replay" in seen:
            need((folder / "search" / f"solution_{case['level']}.json").is_file(), "attempted replay lacks its archived proof")
        evidence[stage] = {"native_status": row["status"], "native_exit": row["exit"]}
    report = folder / "search" / "report.json"
    if report.is_file():
        need(seen["search"]["report_sha256"] == digest(report), "incomplete search report digest differs")
        try:
            result = search_packet(read(report), case, slot.rsplit("-", 1)[-1], common)
            evidence["search_report"] = result
        except (ValueError, KeyError, TypeError, OverflowError, struct.error) as error:
            evidence["search_report_error"] = str(error)
    return {"status": "incomplete", "restored": restored, "evidence": evidence,
            "error": sealed.get("error", sealed["cleanup"].get("error"))}


def audit(run, manifest_override=None):
    need(run.is_dir() and not run.is_symlink() and (run / "terminal.json").is_file(),
         "terminal run is absent")
    terminal = read(run / "terminal.json")
    inventory = verify_inventory(run, terminal)
    plan, cases = load_plan()
    common = plan["common"]
    pre = read(run / "preflight.json")
    preflight_receipt(pre, plan, cases, manifest_override)
    fields(terminal, {"preflight": pre, "fixed_denominator": 2, "order": list(ORDER)}, "terminal")
    arms = terminal["arms"]
    need(type(arms) is dict and arms.keys() == set(ORDER), "terminal must retain all planned slots")
    attempted = any(row["status"] != "blocked" for row in arms.values())
    mirror_count = terminal.get("private_files_verified")
    if attempted:
        need(integer(mirror_count, 1), "started slots lack verified clean private project count")
    for board, case in cases.items():
        staged = run / "fixtures" / f"{board}.json"
        if attempted or staged.exists():
            need(digest(staged) == case["fixture"]["sha256"], f"sealed run fixture differs: {board}")
    observed = {}
    stopped = False
    for slot in ORDER:
        board, _ = slot.rsplit("-", 1)
        case, sealed, folder = cases[board], arms[slot], run / slot
        if sealed["status"] == "blocked":
            need(not folder.exists() and type(sealed["reason"]) is str and sealed["reason"], "blocked slot has evidence or no reason")
            observed[slot] = {"status": "blocked", "reason": sealed["reason"]}
            stopped = True
            continue
        need(not stopped and sealed["status"] in ("incomplete", "qualified", "nonqualifying", "exhausted"),
             "unexpected slot state or slot started after execution stopped")
        restored = restore_arm(folder, run, pre, case, sealed, mirror_count)
        if sealed["status"] == "incomplete":
            observed[slot] = incomplete_arm(folder, pre, case, slot, common, sealed, restored)
        else:
            need(restored, "claimed complete arm did not restore private state")
            observed[slot] = observe_arm(folder, pre, case, slot, common)
            completed_summary(sealed, observed[slot])
        stopped = not restored
    pairs = slot_summary(observed)
    complete = "incomplete" not in pairs.values() and "error" not in terminal
    fields(terminal, {"pairs": pairs, "status": "complete" if complete else "incomplete",
                      "exit": 0 if complete else 2}, "terminal outcome")
    return {"status": terminal["status"], "fixed_denominator": 2, "order": list(ORDER),
            "pairs": pairs, "arms": observed, "revision": pre["revision"], "tree": pre["tree"],
            "freeze_sha256": FREEZE_SHA, "launcher_manifest_sha256": pre["launcher_manifest_sha256"],
            "terminal_sha256": digest(run / "terminal.json"), "artifact_count": len(inventory),
            "qualified_slots": {policy: sum(observed[f"{board}-{policy}"]["status"] == "qualified" for board in PAIRS)
                                for policy in ("on", "off")},
            "prior_102_selected_excluded": plan["cohort"]["prior_102_selected_excluded"],
            "selection_negatives": plan["cohort"]["selection_negatives"]}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True, type=Path)
    parser.add_argument("--manifest-sha256")
    args = parser.parse_args()
    try:
        result = audit(args.run_dir.resolve(), args.manifest_sha256)
    except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError, struct.error,
            subprocess.SubprocessError) as error:
        print(json.dumps({"status": "invalid_evidence", "error": str(error)}))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
