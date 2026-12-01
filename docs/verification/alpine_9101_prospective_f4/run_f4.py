"""Measure only F4 for the frozen prospective 122/v0/9101 fixture."""

import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
PLAN_SHA = "811cfea06b9806e753225ce0cce55d9d1c313ecbfbd24f76f40cd1f3e8b4b4fd"
RAW_MANIFEST_SHA = "c025bc4df2077603613428b7ac788c56a84cd58b1b3f6fd1967badfefc148fc0"
STOCK_HELPERS = {"run_order.py": "013e7dea66784058f6fb002a9f2a1559427c228248c032b2768e02200995ac78",
                 "prepare.py": "194c1ad75966a10cd1952c9fc9fd032b84b53168f967b8ea561d3af7a9007e07"}
LIMITS = {"displacement_mm": 10, "h_mm": 20, "v_mm": 20, "tilt_degrees": 2}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def exact(path, digest):
    raw = path.read_bytes()
    need(sha(raw) == digest, f"Hash differs: {path}")
    return raw


def preflight(repo, engine, raw_dir, manifest):
    plan = json.loads(exact(HERE / "plan.json", PLAN_SHA))
    selection = plan["selection"]

    def git(*args):
        return subprocess.check_output(["git", "--no-optional-locks", "-C", str(repo), *args])

    revision = plan["revision"]
    need(git("rev-parse", f"{revision}^{{tree}}").decode().strip() == plan["tree"], "Pinned Git tree differs")
    for path, digest in plan["source_sha256"].items():
        need(sha(git("show", f"{revision}:{path}")) == digest, f"Pinned source differs: {path}")
    exact(engine, plan["engine"]["sha256"])
    rows = [line.split(maxsplit=1) for line in exact(manifest, RAW_MANIFEST_SHA).decode().splitlines()]
    names = {path for _, path in rows}
    fixture_name = f"level_{selection['level']}.json"
    need(names == {fixture_name, "generation.json", "chapter_03.py"} and len(rows) == 3,
         "Raw manifest does not describe the selected fixture, generation and recipe")
    entries = {path: exact(raw_dir / path, digest) for digest, path in rows}
    generation = json.loads(entries["generation.json"])
    selected = [row for row in generation["levels"] if row["id"] == selection["level"]]
    need(generation["seed"] == selection["seed"] and generation.get("grammar", "v0") == selection["grammar"]
         and len(selected) == 1 and selected[0]["target"] == selection["target_depth"], "Selected generation differs")
    raw = entries[fixture_name]
    fixture = json.loads(raw)
    products = fixture["products"]
    need(fixture["id"] == selection["level"] and fixture["world"] == "alpine"
         and fixture["goal"] == {"type": "remove_percent", "required": 9, "percent": 75}
         and fixture["stars"] == {"three_star_max_shots": 5, "two_star_max_shots": 8}
         and fixture["base_shots"] == 11 and len(products) == 32
         and sum(item["counts_for_goal"] is True for item in products) == 12
         and not fixture.get("ball_sequence") and not fixture["platform"].get("turn_step_degrees")
         and not any(item.get("protected") for item in products), "Selected fixture metadata differs")

    library = repo / "docs/verification/alpine_9105_product_order"
    for path, digest in STOCK_HELPERS.items():
        exact(library / path, digest)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(library))
    try:
        stock = runpy.run_path(str(library / "run_order.py"))
    finally:
        sys.path.pop(0)
    return plan, raw, stock


def stage_view(plan, stage):
    level = plan["selection"]["level"]
    return {
        "engine": plan["engine"],
        "fixture": {"level": level, "objects": 32},
        "controls": {
            "stage_arguments": ["--headless", "--path", "<private-box>", "--fixed-fps", "60", "-s",
                                "res://tests/gameplay/test_stability.gd", "--", str(level)],
            "clear_environment_prefixes": ("SOLVE_", "LAB_"),
            "extra_environment": {"LAB_STRICT_SETTLE": "1", "LAB_LONG_SETTLE": str(int(stage["name"] == "F4_long"))},
            "duration_label_seconds": f"{stage['duration_ticks'] / 60:.1f}",
            "timeout_seconds": stage["timeout_seconds"],
        },
    }


def launch(environment, repo, engine, out, private_base):
    plan, raw, stock = environment
    need(not any(path.is_relative_to(root) for path in (out, private_base) for root in (HERE, repo)),
         "Use output and private base outside source inputs")
    stock["quiet"]()
    out.mkdir()
    receipt = dict(status="incomplete", plan_sha256=PLAN_SHA, raw_manifest_sha256=RAW_MANIFEST_SHA,
                   revision=plan["revision"], tree=plan["tree"], fixture_sha256=sha(raw), stages=[],
                   stage_receipt_sha256={})
    try:
        (out / "level_9101.json").write_bytes(raw)
        with TemporaryDirectory(prefix="ss-125-f4-", dir=private_base) as name:
            private = Path(name)
            project = private / "project"
            project.mkdir()
            stock["export_project"](repo, plan["revision"], project)
            for path, digest in plan["source_sha256"].items():
                exact(project / path, digest)
            stock["vacancies"](project, plan["selection"]["level"])
            stages = plan["controls"]["stages"][:2]
            need([stage["name"] for stage in stages] == ["F4_short", "F4_long"], "Frozen F4 stage order differs")
            log = out / "import.log"
            exit_code = stock["run_process"]([str(engine), "--headless", "--path", str(project), "--import"],
                                             log, private / "import", stage_view(plan, stages[0]), 600, lab=False)
            receipt["import"] = dict(exit=exit_code, log_sha256=sha(log.read_bytes()))
            need(exit_code == 0 and (project / ".godot/imported").is_dir(), "Private project failed to import")
            stock["check_output_errors"](log.read_text(encoding="utf-8").splitlines())
            baseline = stock["snapshot"](project)
            for path, digest in plan["source_sha256"].items():
                need(baseline.get(path) == digest, f"Imported project source differs: {path}")

            try:
                for stage in stages:
                    name = stage["name"]
                    lane = out / name
                    receipt["stages"].append(name)
                    try:
                        result = stock["run_case"](engine, stage_view(plan, stage), project, private, lane,
                                                   "seed_122_v0", raw)
                    finally:
                        stage_receipt = lane / "receipt.json"
                        if stage_receipt.is_file():
                            receipt["stage_receipt_sha256"][name] = sha(stage_receipt.read_bytes())
                    need(stock["snapshot"](project) == baseline, "Private project changed beyond the temporary fixture")
                    if result["verdict"] == "FAIL":
                        receipt.update(f4_verdict="fail", failed_stage=name)
                        break
                    need(all(Decimal(result[field]) <= limit for field, limit in LIMITS.items()),
                         "F4 PASS contradicts a stock printed limit")
                else:
                    receipt["f4_verdict"] = "pass"
            finally:
                receipt["project_unchanged_after_import"] = stock["snapshot"](project) == baseline
            need(receipt["project_unchanged_after_import"], "Private project changed beyond the temporary fixture")
            receipt["status"] = "complete"
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        receipt.update(error=str(error))
    stock["write_json"](out / "terminal.json", receipt)
    return 0 if receipt["status"] == "complete" else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repo", "engine", "raw-dir", "raw-manifest"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--out", type=Path, help="fresh native results directory; omit for offline preflight")
    parser.add_argument("--private-base", type=Path, default=Path("/dev/shm"))
    args = parser.parse_args()
    repo, engine, raw_dir, manifest = (path.resolve() for path in
                                    (args.repo, args.engine, args.raw_dir, args.raw_manifest))
    try:
        env = preflight(repo, engine, raw_dir, manifest)
        if args.out:
            out, private = args.out.resolve(), args.private_base.resolve()
            need(not any(path.is_relative_to(raw_dir) for path in (out, private)),
                 "Raw generated directory must stay unchanged")
            return launch(env, repo, engine, out, private)
        print(json.dumps({"plan_sha256": PLAN_SHA, "raw_manifest_sha256": RAW_MANIFEST_SHA,
                          "revision": env[0]["revision"], "fixture_sha256": sha(env[1]),
                          "planned_stages": ["F4_short", "F4_long"]}, indent=2))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
