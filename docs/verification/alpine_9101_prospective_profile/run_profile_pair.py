"""Compare the frozen holdout's untouched full profile to one private certificate cutoff."""

import argparse
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import subprocess
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
F4_SCRIPT = "698ad2c880bd17ded6408e8f7677feecb530f800727bf8e8b33806060a7fef39"
F4_TERMINAL = "b2e8196b5b20c074dcbf13f4eedac6e0c6f25defe59c9af78cdf80011e9eca4c"
PROFILE_CHECK = "f32ca201a3a0baff34d6f1080f6a3ab24215e9a4298daf1c010c99f2a63bd6cd"
OVERLAY = {
    "certificate_solver.gd": "1acd24b61766e1dff73e3c8cbe5090a418c15e3d24c7b4121d8f62536514e4f4",
    "observe_profile.gd": "780ba49dcdbc2f7c4c23a1f03cb389332c5f191501f1b6663d1fc4cfd125dada",
}
PATCH = "bd3027564b0e1ce03739fbce6c70c67bdc0f06427fb26b1a577e95630908ab28"
TRIAL = "tools/verification/early_stop_trial"
STOCK_SOLVER = "tests/gameplay/support/solver.gd"
ENVIRONMENT = {"controls": {"clear_environment_prefixes": ("SOLVE_", "LAB_")}}
FULL = "stock_full"
OBSERVE = "certificate_observer"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def exact(path, digest):
    raw = path.read_bytes()
    need(sha(raw) == digest, f"Hash differs: {path}")
    return raw


def preflight(repo, engine, raw_dir, manifest, f4_run, profile_check):
    exact(HERE / "run_f4.py", F4_SCRIPT)
    f4 = runpy.run_path(str(HERE / "run_f4.py"))
    plan, raw, stock = f4["preflight"](repo, engine, raw_dir, manifest)
    terminal = json.loads(exact(f4_run / "terminal.json", F4_TERMINAL))
    need(terminal["status"] == "complete" and terminal["f4_verdict"] == "pass"
         and terminal["fixture_sha256"] == sha(raw) and terminal["plan_sha256"] == f4["PLAN_SHA"]
         and terminal["raw_manifest_sha256"] == f4["RAW_MANIFEST_SHA"] and terminal["revision"] == plan["revision"]
         and terminal["tree"] == plan["tree"] and terminal["project_unchanged_after_import"] is True,
         "Frozen F4 eligibility differs")
    for stage in plan["controls"]["stages"][:2]:
        lane = f4_run / stage["name"]
        record = json.loads(exact(lane / "receipt.json", terminal["stage_receipt_sha256"][stage["name"]]))
        log = exact(lane / "stability.log", record["log_sha256"])
        result = stock["parse_stage"](log.decode(), record["exit"], f4["stage_view"](plan, stage))
        need(record["status"] == "complete" and record["metrics"] == result
             and record["fixture_sha256"] == record["fixture_sha256_after"] == sha(raw)
             and result["verdict"] == "PASS" and result["displacement_mm"] == "2.50",
             "F4 stage receipt differs")
    need((f4_run / "level_9101.json").read_bytes() == raw, "Frozen F4 fixture differs")

    overlays = {name: exact(HERE / name, digest) for name, digest in OVERLAY.items()}
    backwards = subprocess.check_output(
        ["patch", "--silent", "--reverse", "--output=-", str(HERE / "certificate_solver.gd")],
        input=exact(HERE / "certificate-solver.patch", PATCH),
    )
    need(sha(backwards) == plan["source_sha256"][STOCK_SOLVER], "Observer does not reverse to the exact stock solver")
    exact(profile_check, PROFILE_CHECK)
    return plan, raw, stock, runpy.run_path(str(profile_check)), overlays


def stock_profile(plan, raw, parser, status, log):
    need(type(status) is int and status == 0, f"Stock profile exit: {status}")
    game = {"level": 9101, "objects": 32, "effective_goal_supply": 12, "raw_required": 9, "stars": [5, 8]}
    return parser["parse_profile"](log.decode(), status, plan["engine"]["version"], game, raw, 5)


def observed_profile(plan, raw, stock, status, log):
    need(type(status) is int and status == 0, f"Observer profile exit: {status}")
    lines = log.decode().splitlines()
    stock["check_output_errors"](lines)
    need(not any(line.startswith("CERTIFICATE_PROFILE_ERROR ") for line in lines), "Observer reported a native error")
    need([line for line in lines if line.startswith("Godot Engine ")]
         == [f"Godot Engine v{plan['engine']['version']} - https://godotengine.org"], "Observer engine banner differs")
    marker = "CERTIFICATE_PROFILE "
    packets = [line.removeprefix(marker) for line in lines if line.startswith(marker)]
    need(len(packets) == 1, "Missing or duplicate observer packet")
    data = json.loads(packets[0])
    need(type(data) is dict, "Observer packet is not an object")
    expected = dict(level=9101, fixture_sha256=sha(raw), objects=32, counting_supply=12, raw_required=9, raw_stars=[5, 8],
                    ammo_override=5, depth_cap=5, goal_override=999, effective_goal=12, beam_width=2,
                    offsets_per_body=3, batch_size=40, max_candidates=150, jitter_seed=1)
    need(all(data.get(key) == value and type(data[key]) is type(value) for key, value in expected.items())
         and type(data.get("jitter")) in (int, float) and data["jitter"] == 0, "Observer profile controls differ")
    counts, rosters, sims, depth = (data.get(key) for key in ("counts", "left_rosters", "simulations", "certificate_depth"))
    need(type(counts) is list and type(rosters) is list and len(counts) == len(rosters) <= 5
         and all(type(value) is int and 0 <= value <= 12 for value in counts)
         and type(sims) is int and sims > 0 and type(depth) is int and 0 <= depth < 3,
         "Malformed observer accounting")
    need(type(data.get("stock_solved")) is bool
         and (depth == 0 or (not data["stock_solved"] and depth == len(counts) and counts[-1] >= 11)),
         "Observer cutoff contradicts completed-depth data or stock win precedence")
    order = {f"{p['id']}:{p['product_id']}": i for i, p in enumerate(json.loads(raw)["products"])}
    for roster in rosters:
        need(type(roster) is list and all(type(token) is str and token in order for token in roster)
             and len(roster) == len(set(roster)) and roster == sorted(roster, key=order.get),
             "Observer roster is not an ordered subset of authored products")
    return dict(counts=counts, rosters=rosters, simulations=sims, certificate_depth=depth)


def compare(full, observer, gates):
    depth = observer["certificate_depth"]
    counts, rosters = full["counts"], full["rosters"]
    # A stock depth with a later logged result proves that a next depth really ran.
    expected_depth = next((i for i, count in enumerate(counts[:-1], 1) if i < 3 and count >= 11), 0)
    decision = "parity_miss"
    cost = None
    if depth:
        if (depth == expected_depth and observer["counts"] == counts[:depth] and observer["rosters"] == rosters[:depth]
                and gates["failed_filter"] in (5, 6)):
            decision = "matched_cutoff"
            delta = observer["simulations"] - full["simulations"]
            cost = dict(delta_observer_minus_full=delta, saved_simulations=-delta if delta < 0 else None)
    elif not expected_depth and all(full[key] == observer[key] for key in ("counts", "rosters", "simulations")):
        decision = "matched_no_cutoff"
    return dict(validation=decision, full=full, observer=observer, full_stock_gates=gates,
                comparable_simulation_cost=cost)


def command(engine, project, arm):
    script_args = {
        FULL: ("res://tools/gameplay/removal_profile.gd", ["9101", "9101", "5"]),
        OBSERVE: (f"res://{TRIAL}/observe_profile.gd", ["9101", "5", "5"]),
    }
    script, args = script_args[arm]
    return [str(engine), "--headless", "--path", str(project), "--fixed-fps", "60", "-s", script, "--", *args]


def measure(environment, engine, project, private, lane, arm, current):
    plan, raw, stock, parser, overlays = environment
    lane.mkdir()
    target = stock["vacancies"](project, 9101)
    overlay = project / TRIAL
    need(not overlay.exists() and not overlay.is_symlink(), "Private study overlay already exists")
    installed, overlay_owned = False, False
    try:
        if arm == OBSERVE:
            overlay.mkdir()
            overlay_owned = True
            for name, data in overlays.items():
                (overlay / name).write_bytes(data)
        with target.open("xb") as stream:
            installed = True
            stream.write(raw)
        log = lane / "profile.log"
        argv = command(engine, project, arm)
        current.update(argv=argv, fixture_sha256_before=sha(target.read_bytes()), status="incomplete")
        need(current["fixture_sha256_before"] == sha(raw), "Installed profile fixture differs")
        exit_code = stock["run_process"](argv, log, private / arm, ENVIRONMENT, 600, lab=False)
        log_raw = log.read_bytes()
        current.update(exit=exit_code, log_sha256=sha(log_raw), fixture_sha256_after=sha(target.read_bytes()))
        need(current["fixture_sha256_after"] == sha(raw), "Profile fixture changed")
        if arm == OBSERVE:
            for name, digest in OVERLAY.items():
                exact(overlay / name, digest)
            metrics = observed_profile(plan, raw, stock, exit_code, log_raw)
        else:
            metrics = stock_profile(plan, raw, parser, exit_code, log_raw)
        current.update(status="complete", metrics=metrics)
        return metrics
    finally:
        if installed:
            target.unlink(missing_ok=True)
        if overlay_owned:
            shutil.rmtree(overlay)


def launch(environment, repo, engine, out, private_base):
    plan, raw, stock, parser, _ = environment
    need(not any(path.is_relative_to(root) for path in (out, private_base) for root in (HERE, repo)),
         "Use output and private base outside source inputs")
    stock["quiet"]()
    out.mkdir()
    receipt = dict(status="incomplete", revision=plan["revision"], tree=plan["tree"],
                   plan_sha256=sha((HERE / "plan.json").read_bytes()), fixture_sha256=sha(raw),
                   f4_terminal_sha256=F4_TERMINAL, overlays=OVERLAY, arms={})
    try:
        (out / "level_9101.json").write_bytes(raw)
        with TemporaryDirectory(prefix="ss-122-certificate-", dir=private_base) as name:
            private = Path(name)
            project = private / "project"
            project.mkdir()
            stock["export_project"](repo, plan["revision"], project)
            for path, digest in plan["source_sha256"].items():
                exact(project / path, digest)
            stock["vacancies"](project, 9101)
            log = out / "import.log"
            exit_code = stock["run_process"]([str(engine), "--headless", "--path", str(project), "--import"],
                                             log, private / "import", ENVIRONMENT, 600, lab=False)
            receipt["import"] = dict(exit=exit_code, log_sha256=sha(log.read_bytes()))
            need(exit_code == 0 and (project / ".godot/imported").is_dir(), "Private project failed to import")
            stock["check_output_errors"](log.read_text().splitlines())
            baseline = stock["snapshot"](project)
            for path, digest in plan["source_sha256"].items():
                need(baseline.get(path) == digest, f"Imported project source differs: {path}")
            try:
                results = {}
                for arm in (FULL, OBSERVE):
                    receipt["arms"][arm] = {}
                    results[arm] = measure(environment, engine, project, private, out / arm, arm, receipt["arms"][arm])
                    need(stock["snapshot"](project) == baseline, "Private project changed beyond trial overlays")
            finally:
                receipt["project_unchanged_after_import"] = stock["snapshot"](project) == baseline
            full = results[FULL]
            gates = parser["stock_gates"](full["counts"], 4, 12)
            receipt.update(status="complete", comparison=compare(full, results[OBSERVE], gates))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        receipt.update(error=str(error))
    stock["write_json"](out / "terminal.json", receipt)
    return 0 if receipt["status"] == "complete" else 2


def check_run(environment, source):
    plan, raw, stock, parser, _ = environment
    receipt = json.loads((source / "terminal.json").read_bytes())
    need(receipt["status"] == "complete" and receipt["revision"] == plan["revision"]
         and receipt["tree"] == plan["tree"] and receipt["plan_sha256"] == sha((HERE / "plan.json").read_bytes())
         and receipt["fixture_sha256"] == sha(raw) and receipt["f4_terminal_sha256"] == F4_TERMINAL
         and receipt["overlays"] == OVERLAY and receipt["project_unchanged_after_import"] is True,
         "Terminal identities or cleanup differ")
    need((source / "level_9101.json").read_bytes() == raw
         and receipt["import"] == {"exit": 0, "log_sha256": sha((source / "import.log").read_bytes())}
         and list(receipt["arms"]) == [FULL, OBSERVE], "Fixture, import or measured arm order differs")
    results = {}
    for arm, record in receipt["arms"].items():
        argv = record["argv"]
        need(argv == command(argv[0], argv[3], arm) and record["status"] == "complete"
             and record["fixture_sha256_before"] == record["fixture_sha256_after"] == sha(raw),
             "Profile command or fixture receipt differs")
        log = exact(source / arm / "profile.log", record["log_sha256"])
        if arm == FULL:
            metrics = stock_profile(plan, raw, parser, record["exit"], log)
        else:
            metrics = observed_profile(plan, raw, stock, record["exit"], log)
        need(metrics == record["metrics"], "Profile raw readback differs")
        results[arm] = metrics
    full = results[FULL]
    result = compare(full, results[OBSERVE], parser["stock_gates"](full["counts"], 4, 12))
    need(result == receipt["comparison"], "Terminal comparison differs")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    keys = ("repo", "engine", "raw-dir", "raw-manifest", "f4-run", "profile-check")
    for key in keys:
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--private-base", type=Path, default=Path("/dev/shm"))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--out", type=Path, help="fresh native results directory; omit for offline preflight")
    mode.add_argument("--check-run", type=Path, help="read a closed run offline")
    args = parser.parse_args()
    inputs = tuple(getattr(args, key.replace("-", "_")).resolve() for key in keys)
    try:
        environment = preflight(*inputs)
        if args.out:
            out, private = args.out.resolve(), args.private_base.resolve()
            need(not any(target.is_relative_to(root) for target in (out, private) for root in (inputs[2], inputs[4])),
                 "Raw and F4 evidence directories must stay unchanged")
            return launch(environment, inputs[0], inputs[1], out, private)
        if args.check_run:
            result = check_run(environment, args.check_run.resolve())
        else:
            plan, raw, _, _, _ = environment
            result = dict(revision=plan["revision"], fixture_sha256=sha(raw), f4_terminal_sha256=F4_TERMINAL,
                          order=[FULL, OBSERVE], verified_stock_reverse_patch=True)
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
