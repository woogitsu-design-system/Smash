"""Verify the frozen prospective slot and its two F4 observations offline."""

import argparse
import ast
from decimal import Decimal
import json
from pathlib import Path
import runpy
import subprocess
import sys

from run_f4 import HERE, LIMITS, PLAN_SHA, RAW_MANIFEST_SHA, STOCK_HELPERS, exact, need, sha, stage_view


RUNNER_MANIFEST = "f3dae24b4a4777b38db3eb309b8345af4902cbe0837f1ed78543137a28b4f529"
TERMINAL_SHA256 = "b2e8196b5b20c074dcbf13f4eedac6e0c6f25defe59c9af78cdf80011e9eca4c"
LIBRARY = Path("docs/verification/alpine_9105_product_order")


def verified_files(manifest, digest):
    rows = [line.split(maxsplit=1) for line in exact(HERE / manifest, digest).decode().splitlines()]
    need(len({name for _, name in rows}) == len(rows), f"Duplicate entry in {manifest}")
    return {name: exact(HERE / name, expected) for expected, name in rows}


def check(repo, raw_run=None, raw_dir=None, raw_manifest=None):
    verified_files("f4-runner.sha256", RUNNER_MANIFEST)
    plan = json.loads(exact(HERE / "plan.json", PLAN_SHA))
    selection = plan["selection"]
    revision = plan["revision"]

    def git(*args):
        return subprocess.check_output(["git", "--no-optional-locks", "-C", str(repo), *args])

    need(git("rev-parse", f"{revision}^{{tree}}").decode().strip() == plan["tree"], "Measured Git tree differs")
    for path, digest in plan["source_sha256"].items():
        need(sha(git("show", f"{revision}:{path}")) == digest, f"Measured source differs: {path}")

    fixture_name = f"level_{selection['level']}.json"
    originals = verified_files("raw-generation.sha256", RAW_MANIFEST_SHA)
    need(set(originals) == {fixture_name, "generation.json", "chapter_03.py"},
         "Frozen generation manifest describes unexpected files")
    generation = json.loads(originals["generation.json"])
    candidates = [row for row in generation["levels"] if row["target"] >= 4]
    chosen = min(candidates, key=lambda row: row["id"])
    need(generation["seed"] == selection["seed"] and generation.get("grammar", "v0") == selection["grammar"]
         and (chosen["id"], chosen["target"]) == (selection["level"], selection["target_depth"])
         and sum(row["id"] == chosen["id"] for row in generation["levels"]) == 1,
         "Frozen prospective selection differs")
    chapter, = ast.parse(originals["chapter_03.py"]).body
    need(isinstance(chapter, ast.Assign) and len(chapter.targets) == 1
         and isinstance(chapter.targets[0], ast.Name) and chapter.targets[0].id == "LEVELS",
         "Generated recipe is not a literal LEVELS assignment")
    recipe, = (row for row in ast.literal_eval(chapter.value) if row["id"] == chosen["id"])
    need(f"seed={selection['seed']}," in recipe["design"] and f"draw={chosen['draw']}," in recipe["design"]
         and recipe["design"].endswith(f"target={chosen['target']}"), "Selected recipe provenance differs")

    raw = originals[fixture_name]
    fixture = json.loads(raw)
    products = fixture["products"]
    supply = sum(item["counts_for_goal"] is True and not item.get("protected", False) for item in products)
    recipe_goal = recipe["goal"]
    required = (supply * recipe_goal["percent"] + 99) // 100
    need(fixture["id"] == selection["level"] and recipe["world"] == fixture["world"] == "alpine"
         and fixture["design"] == recipe["design"]
         and recipe_goal == {"type": "remove_percent", "required": 2, "percent": 75}
         and fixture["goal"] == dict(recipe_goal, required=required) and required == 9
         and fixture["stars"] == {"three_star_max_shots": 5, "two_star_max_shots": 8}
         and recipe["stars"] == [5, 8] and fixture["base_shots"] == recipe["shots"] == 11
         and len(products) == 32 and supply == 12 and not fixture.get("ball_sequence")
         and not fixture["platform"].get("turn_step_degrees") and not any(item.get("protected") for item in products),
         "Selected fixture controls differ")

    library = repo / LIBRARY
    for name, digest in STOCK_HELPERS.items():
        exact(library / name, digest)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(library))
    try:
        stock = runpy.run_path(str(library / "run_order.py"))
    finally:
        sys.path.pop(0)
    terminal = json.loads(exact(HERE / "terminal.json", TERMINAL_SHA256))
    stages = plan["controls"]["stages"][:2]
    stage_names = [stage["name"] for stage in stages]
    need(terminal["status"] == "complete" and terminal["f4_verdict"] == "pass"
         and terminal["project_unchanged_after_import"] is True
         and terminal["plan_sha256"] == PLAN_SHA and terminal["raw_manifest_sha256"] == RAW_MANIFEST_SHA
         and (terminal["revision"], terminal["tree"]) == (revision, plan["tree"])
         and terminal["fixture_sha256"] == sha(raw) and terminal["stages"] == stage_names == ["F4_short", "F4_long"]
         and set(terminal["stage_receipt_sha256"]) == set(stage_names), "F4 terminal identity or cleanup differs")
    import_log = exact(HERE / "import.log", terminal["import"]["log_sha256"])
    need(terminal["import"]["exit"] == 0, "Isolated project import failed")
    stock["check_output_errors"](import_log.decode().splitlines())

    results = {}
    archived_paths = [fixture_name, "terminal.json", "import.log"]
    projects = set()
    for stage in stages:
        name = stage["name"]
        view = stage_view(plan, stage)
        receipt_path, log_path = f"{name}/receipt.json", f"{name}/stability.log"
        archived_paths.extend((receipt_path, log_path))
        receipt = json.loads(exact(HERE / receipt_path, terminal["stage_receipt_sha256"][name]))
        log = exact(HERE / log_path, receipt["log_sha256"])
        argv = receipt["argv"]
        project = Path(argv[3])
        projects.add(project)
        need(Path(argv[0]).is_absolute() and project.is_absolute()
             and argv[1:] == [str(project) if arg == "<private-box>" else arg
                              for arg in view["controls"]["stage_arguments"]]
             and receipt["arm"] == f"seed_{selection['seed']}_{selection['grammar']}"
             and receipt["status"] == "complete" and receipt["fixture_sha256"] == receipt["fixture_sha256_after"] == sha(raw),
             f"{name}: command or installed fixture differs")
        result = stock["parse_stage"](log.decode(), receipt["exit"], view)
        need(result == receipt["metrics"] and result["verdict"] == "PASS"
             and all(Decimal(result[name]) <= limit for name, limit in LIMITS.items()),
             f"{name}: parsed stock PASS differs from receipt")
        results[name] = result
    need(len(projects) == 1, "The F4 stages name different isolated projects")

    if raw_run is not None:
        for path in archived_paths:
            need((raw_run / path).read_bytes() == (HERE / path).read_bytes(), f"Original run differs: {path}")
    if raw_dir is not None:
        for path, value in originals.items():
            need((raw_dir / path).read_bytes() == value, f"Original generation differs: {path}")
    if raw_manifest is not None:
        need(raw_manifest.read_bytes() == (HERE / "raw-generation.sha256").read_bytes(),
             "Original generation manifest differs")

    return {"status": "verified", "scope": "F4_only", "seed": selection["seed"], "grammar": selection["grammar"],
            "level": selection["level"], "target_depth": selection["target_depth"], "counting_supply": supply,
            "fixture_sha256": sha(raw), "f4_verdict": "pass", "stages": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="repository with pinned source and earlier archives")
    parser.add_argument("--raw-run", type=Path, help="optionally compare original scratch artifacts byte for byte")
    parser.add_argument("--raw-dir", type=Path, help="optionally compare selected raw generation files byte for byte")
    parser.add_argument("--raw-manifest", type=Path, help="optionally compare the original frozen generation manifest")
    args = parser.parse_args()
    try:
        print(json.dumps(check(args.repo, args.raw_run, args.raw_dir, args.raw_manifest), indent=2))
    except (OSError, ValueError, KeyError, TypeError, IndexError, SyntaxError, subprocess.SubprocessError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
