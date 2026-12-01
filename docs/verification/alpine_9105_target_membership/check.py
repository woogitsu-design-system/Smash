"""Verify the frozen target-membership trial and its archived comparators offline."""

import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys

from run_candidate import HERE, PLAN_SHA, exact, need, sha, stage_result, terminal_gate


RUNNER_MANIFEST = "32ade249413527d280a1127f44d6961f04d4ab26c8ea8270dbb9c0f30c144a79"
TERMINAL_SHA256 = "a47eef81af6190454d68a768e1606037ba09625c156f4e6418346db51781ddad"
ARCHIVES = {
    "short": ("alpine_9105_product_order", "cf5e86a44a41ca8e3503c6028b2c2e1e1634e5fb1181e506b030a621621253e3"),
    "long": ("alpine_9105_product_order_long", "6385b8f5b49c2a40fb34d90c65126eb15d339b84bbf0cfae8269edbb43ad4387"),
    "profile": ("alpine_9105_product_order_profile", "ec0a5f8e4c6e05ce5340d9efe7c42f0654876be47d169b0c7c9007dc51ae5e3e"),
    "original": ("alpine_9105_product_order_profile_neutral", "d2bde599101261710511fd98b827a7093896d48c3564a20417db83299bf93f16"),
}


def verify_manifest(directory, name, digest):
    for line in exact(directory / name, digest).decode().splitlines():
        expected, relative = line.split(maxsplit=1)
        exact(directory / relative, expected)


def counted_tokens(items):
    return {f"{item['id']}:{item['product_id']}" for item in items
            if item["counts_for_goal"] and not item.get("protected", False)}


def prior_packet(directory, pin, log_path):
    terminal = json.loads(exact(directory / "terminal.json", pin["terminal_sha256"]))
    need(terminal["status"] == "complete", f"Prior receipt is incomplete: {directory.name}")
    return terminal, exact(directory / log_path, pin["raw_log_sha256"])


def check(repo, raw_run=None):
    verify_manifest(HERE, "runner.sha256", RUNNER_MANIFEST)
    plan = json.loads(exact(HERE / "plan.json", PLAN_SHA))
    fixture, prior, controls = (plan[key] for key in ("fixture", "prior", "controls"))
    revision = plan["revision"]

    def git(*args):
        return subprocess.check_output(["git", "--no-optional-locks", "-C", str(repo), *args])

    need(git("rev-parse", f"{revision}^{{tree}}").decode().strip() == plan["tree"], "Measured Git tree differs")
    for path, digest in plan["source_sha256"].items():
        need(sha(git("show", f"{revision}:{path}")) == digest, f"Measured source differs: {path}")

    archives = {}
    for key, (name, digest) in ARCHIVES.items():
        archives[key] = repo / "docs" / "verification" / name
        verify_manifest(archives[key], "SHA256SUMS", digest)
    baseline_raw = exact(repo / fixture["baseline_archive_path"], fixture["baseline_sha256"])
    raw = exact(HERE / fixture["candidate_path"], fixture["candidate_sha256"])
    candidate = json.loads(raw)
    baseline = json.loads(baseline_raw)
    base_items, candidate_items = baseline["products"], candidate["products"]
    changes = {}
    for before, after in zip(base_items, candidate_items, strict=True):
        if before["counts_for_goal"] != after["counts_for_goal"]:
            changes[before["id"]] = {"from": before["counts_for_goal"], "to": after["counts_for_goal"]}
            before["counts_for_goal"] = after["counts_for_goal"]
    tokens = counted_tokens(candidate_items)
    goal = candidate["goal"]
    need(changes == fixture["counting_changes"] and baseline == candidate
         and [item["id"] for item in candidate_items[:4]] == fixture["product_prefix"]
         and candidate["id"] == fixture["level"] and len(candidate_items) == fixture["objects"]
         and (len(tokens), goal["type"], goal["required"], goal["percent"])
         == (fixture["effective_goal_supply"], fixture["type"], fixture["raw_required"], fixture["raw_percent"]),
         "Candidate differs from the reversal beyond the four frozen designations")

    long, long_log = prior_packet(archives["long"], prior["reversal_long_F4"], "2-reverse_ground/stability.log")
    long_lane = long["lanes"]["reverse_ground"]
    need(long_lane["status"] == "complete" and long_lane["exit"] == 0
         and long_lane["fixture_sha256"] == long_lane["fixture_sha256_after"] == sha(baseline_raw)
         and long_lane["log_sha256"] == sha(long_log)
         and long_lane["metrics"]["verdict"] == prior["reversal_long_F4"]["verdict"]
         and long_lane["metrics"]["displacement_mm"] == prior["reversal_long_F4"]["mm"],
         "Prior reversal long F4 differs")
    short_log = (archives["short"] / "1-2-reverse_ground/stability.log").read_bytes()
    reversal, reverse_log = prior_packet(archives["profile"], prior["reversal_profile"], "profile.log")
    original, _ = prior_packet(archives["original"], prior["original_diagnostic_profile"], "profile.log")
    reverse_plan = json.loads((archives["profile"] / "plan.json").read_bytes())
    original_profile = original["comparison"]["diagnostic_profile"]["original"]
    profile_reader = runpy.run_path(str(archives["profile"] / "check_profile.py"))
    reverse_result = profile_reader["readback"](reverse_plan, baseline_raw, reverse_log, reversal["profile_exit"])
    target_stage = controls["stages"][-1]
    need(reverse_result == reversal["readback"] and reverse_result["counts"] == prior["reversal_profile"]["profile"]
         and reverse_result["required"] == prior["reversal_profile"]["calibrated_q"]
         and reverse_result["failed_filter"] == prior["reversal_profile"]["failed_filter"]
         and reverse_result["simulations"] == prior["reversal_profile"]["simulations"]
         and target_stage["argv"] == reverse_plan["controls"]["stage_arguments"]
         and target_stage["effective"] == reverse_plan["controls"]["effective"]
         and target_stage["depth_cap"] == reverse_plan["controls"]["profile_depth_cap"],
         "Prior reversal profile or matched controls differ")
    need(original["official_original_failed_filter"] == prior["original_diagnostic_profile"]["official_failed_filter"]
         and original_profile["counts"] == prior["original_diagnostic_profile"]["profile"]
         and original_profile["required"] == prior["original_diagnostic_profile"]["calibrated_q"],
         "Prior original diagnostic differs")

    retallied = {arm: [len(tokens) - len(tokens.intersection(roster)) for roster in result["rosters"]]
                 for arm, result in (("original", original_profile), ("reversal", reverse_result))}
    arithmetic = prior["arithmetic_only"]
    need(all(counts == arithmetic[f"retallied_{arm}"] for arm, counts in retallied.items()),
         "Archived-roster arithmetic differs")

    sys.dont_write_bytecode = True
    sys.path.insert(0, str(archives["short"]))
    try:
        stock = runpy.run_path(str(archives["short"] / "run_order.py"))
    finally:
        sys.path.pop(0)
    environment = plan, raw, stock, profile_reader
    run = json.loads(exact(HERE / "terminal.json", TERMINAL_SHA256))
    need(run["status"] == "complete" and run["plan_sha256"] == PLAN_SHA
         and run["revision"] == revision and run["tree"] == plan["tree"]
         and run["project_unchanged_after_import"] is True, "Candidate terminal identity or cleanup differs")
    import_log = exact(HERE / "import.log", run["import"]["log_sha256"])
    need(run["import"]["exit"] == 0, "Isolated project import failed")
    stock["check_output_errors"](import_log.decode().splitlines())

    results = {}
    recorded_project = None
    archived_logs = []
    observed = None
    for stage, record in zip(controls["stages"], run["stages"], strict=True):
        name = stage["name"]
        need(observed is None and (name, "complete") == (record["name"], record["status"]),
             "Candidate stage ran past its stop rule")
        argv = record["argv"]
        project = Path(argv[3])
        recorded_project = recorded_project or project
        need(Path(argv[0]).is_absolute() and project.is_absolute() and project == recorded_project
             and argv[1:] == [str(project) if arg == "<private-box>" else arg for arg in stage["argv"]]
             and record["fixture_sha256_before"] == record["fixture_sha256_after"] == sha(raw),
             f"{name}: command or installed candidate differs")
        log_path = f"{name}/" + ("profile.log" if name == "profile" else "stability.log")
        archived_logs.append(log_path)
        log = exact(HERE / log_path, record["log_sha256"])
        result = stage_result(environment, stage, record["exit"], log)
        need(result == record["metrics"], f"{name}: native parse disagrees with receipt")
        if name != "profile":
            need(result["verdict"] == "PASS" and log == (short_log if name == "F4_short" else long_log),
                 f"{name}: matched reversal endpoint differs")
        results[name] = result
        observed = terminal_gate(name, result)

    profile = results["profile"]
    counts = profile["counts"]
    target = fixture["target_depth"]
    required = min(len(tokens) - 1, counts[min(target, len(counts)) - 1])
    limit = 0.65 * required
    need(observed == run["terminal_gate"] == "F5" and profile["required"] == required
         and profile["opening_removals"] == counts[0] > limit and profile["first_crossing"] is None,
         "Candidate measured F5/F6 disposition differs")

    if raw_run is not None:
        for path in ("candidate.json", "terminal.json", "import.log", *archived_logs):
            need((raw_run / path).read_bytes() == (HERE / path).read_bytes(), f"Original differs: {path}")
    return {"status": "verified", "fixture_sha256": sha(raw), "counting_changes": changes,
            "stages": results, "terminal_gate": observed, "F6_status": "unreached",
            "matched_F4_logs": "byte_identical", "arithmetic_only_retallied_archived_rosters": retallied}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="repository with pinned source and earlier archives")
    parser.add_argument("--raw-run", type=Path, help="optionally compare original scratch artifacts byte for byte")
    args = parser.parse_args()
    try:
        print(json.dumps(check(args.repo, args.raw_run), indent=2))
    except (OSError, ValueError, KeyError, TypeError, IndexError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
