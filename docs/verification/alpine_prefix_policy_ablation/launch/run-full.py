"""One stock full-scene replay of the archived exact 41/9102 opener."""
import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import runpy
import shutil
import signal
import struct
import subprocess
import tempfile


STUDY = Path(__file__).resolve().parent
WORK = STUDY.parent
REPO = WORK / "Snack-smash"
PRE = WORK / "9102-opener-full-preflight"
LITE = WORK / "9102-opener-run/run-1"
STOCK = WORK / "late-settle-preflight/run-stock.py"
ENGINE = WORK / "toolchain/bin/Godot_v4.6-stable_linux.x86_64"
ENGINE_SHA = "9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898"
ENGINE_VERSION = "4.6.stable.official.89cea1439"
STOCK_SHA = "11c0ef8f447bcfabc8fd276f7c5882b6bbd311fe04a5910bf9673841d570267a"
FREEZE_SHA = "ae0506a3909ff45d38197576a380c1f9f5dc378f89a4750335af53a00c21a32f"
FIXTURE_SHA = "0914c4307392b7def6bd902e7deea66184588b9c430a206b164e8f6a8744f368"
PROOF_SHA = "98845c5a226267ed0415d39a0f5725506ea90fac41957d9326a8cbc18beb01f5"
SOURCE = "0eaea9ac93fa3f430d0052201feb9ee9fcc7ab42"
LITE_REVISION = "5214d77a5b4e51b9211c2c69bf8c1fedba8995f7"
ARCHIVE_HEAD = "90e2967fcfcc31ccc8d38343b98cb808e9d5e234"
BOX = Path("/tmp/ssbox/lead")
TARGET = BOX / "tests/gameplay/levels/level_9102.json"
SHADOW = BOX / "data/levels/level_9102.json"
FIXTURE = REPO / "docs/verification/alpine_9102_column_offset/seed_41_level_9102_minus.json"
PROOF = LITE / "one-aim.json"
DRIVER = "tools/gameplay/gen/replay_progress.gd"
CACHE_PLAN = {"sandbox": str(BOX), "cases": [{"level": 9102}]}
ENV_PREFIXES = ("SOLVE_", "LAB_", "SS_", "UI_", "SNACK_", "GODOT_")
ENV_NAMES = ("PROFILE_LEFT",)
OVERRIDES = {"SOLVE_REAL": "1"}
SHUTDOWN = re.compile(r"(?:ERROR: \d+ resources still in use|WARNING: ObjectDB instances leaked) at exit \(run with --verbose for details\)\.")


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def vacant(path):
    return not path.exists() and not path.is_symlink()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def decode(raw):
    obj = json.loads(raw, object_pairs_hook=unique_object)
    need(isinstance(obj, dict), "Expected one JSON object")
    return obj


def pins(manifest, directory, sha):
    result = {}
    for line in manifest.read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        file = (directory / name).resolve()
        need(file not in result and sha(file) == expected, f"Pinned input changed: {file}")
        result[file] = expected
    return result


@contextmanager
def lead_lock():
    with BOX.with_suffix(".lock").open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def preflight(revision, manifest_digest, stock):
    git, sha = stock["git"], stock["sha"]
    manifest = STUDY / "launcher.sha256"
    need(sha(manifest) == manifest_digest, "Launcher manifest changed")
    launcher = pins(manifest, STUDY, sha)
    frozen = PRE / "freeze.sha256"
    need({Path(__file__).resolve(), frozen, STOCK} <= launcher.keys() and launcher[frozen] == FREEZE_SHA,
         "Original freeze or required launcher input changed")
    freeze = pins(frozen, PRE, sha)
    need({PRE / name for name in ("plan.md", "evidence.sha256", "source.sha256")} == freeze.keys(),
         "Original freeze inventory changed")
    evidence = pins(PRE / "evidence.sha256", PRE, sha)
    source = pins(PRE / "source.sha256", REPO, sha)
    activated = shutil.which("godot")
    need(evidence[ENGINE] == ENGINE_SHA and os.access(ENGINE, os.X_OK)
         and activated is not None and Path(activated).resolve() == ENGINE,
         "Activate the exact pinned Godot toolchain")
    need(re.fullmatch(r"[a-f0-9]{40}", revision)
         and revision == git("rev-parse", "HEAD").decode().strip() == git("rev-parse", "origin/main").decode().strip(),
         "Use the exact merged #75 revision")
    parents = git("show", "-s", "--format=%P", revision).decode().split()
    need(revision != ARCHIVE_HEAD and parents in ([LITE_REVISION], [LITE_REVISION, ARCHIVE_HEAD])
         and git("rev-parse", revision + "^{tree}") == git("rev-parse", ARCHIVE_HEAD + "^{tree}"),
         "Checkout does not match the merged #75 archive")
    need(not git("status", "--porcelain"), "Source checkout is dirty")
    for reference in (SOURCE, LITE_REVISION):
        need(not git("diff", "--name-only", reference, revision, "--", ".", ":!docs"),
             f"Launch source differs from {reference} outside docs")
    fixture = decode(FIXTURE.read_bytes())
    need(evidence[FIXTURE] == FIXTURE_SHA and fixture["id"] == 9102
         and fixture["goal"] == {"type": "break_ice", "required": 3} and fixture["base_shots"] == 11
         and fixture["stars"]["three_star_max_shots"] == 5,
         "Published fixture or its ordinary controls changed")
    proof = decode(PROOF.read_bytes())
    shots = proof["shots"]
    need(evidence[PROOF] == PROOF_SHA and proof["level"] == 9102 and proof["fixture_sha256"] == FIXTURE_SHA
         and isinstance(shots, list) and len(shots) == 1 and isinstance(shots[0], list) and len(shots[0]) == 3
         and all(type(value) is float and math.isfinite(value) and struct.unpack("f", struct.pack("f", value))[0] == value
                 for value in shots[0]), "Archived one-aim identity or full precision differs")
    terminal = decode((LITE / "terminal.json").read_bytes())
    gate = decode((LITE / "replay.gate.json").read_bytes())
    native = decode((LITE / "replay.native.json").read_bytes())
    need(terminal["status"] == "complete" and terminal["preflight"]["revision"] == LITE_REVISION
         and terminal["replay"] == native and terminal["replay_gate"] == gate["result"] and gate["exit"] == 0
         and native["environment"] == {} and native["exit"] == 0
         and gate["result"]["proof_sha256"] == PROOF_SHA and gate["result"]["fixture_sha256"] == FIXTURE_SHA
         and gate["result"]["replay"] == {"removed": [3], "won": True}
         and gate["result"]["strict_all_fired_three_star_win"] is True,
         "Archived ordinary lite eligibility differs")
    stock["empty_godot_window"]()
    need(all(vacant(path) for path in (TARGET, SHADOW)), "Private fixture path or shadow is occupied")
    index_sha = source[REPO / "data/levels/index.json"]
    cache_files = stock["verify_cache"](CACHE_PLAN, index_sha)
    return {
        "revision": revision, "source_revision": SOURCE, "lite_revision": LITE_REVISION, "archive_head": ARCHIVE_HEAD,
        "freeze_sha256": FREEZE_SHA, "launcher_manifest_sha256": manifest_digest,
        "sandbox": str(BOX), "seed": 41, "level": 9102, "fixture_sha256": FIXTURE_SHA,
        "fixture_source": str(FIXTURE), "fixture_path": str(TARGET), "proof_path": str(PROOF), "proof_sha256": PROOF_SHA,
        "engine": str(ENGINE), "engine_version": ENGINE_VERSION, "engine_sha256": ENGINE_SHA,
        "driver": DRIVER, "driver_sha256": source[REPO / DRIVER], "fixed_fps": 60, "timeout_s": 1200,
        "private_files_verified": cache_files, "ordinary": {"required": 3, "base_shots": 11, "three_star_cap": 5},
        "campaign_index_sha256": index_sha,
    }


def classify(path, exit_code, version):
    need(type(exit_code) is int and exit_code == 0, f"Full replay did not exit successfully: {exit_code}")
    lines = path.read_text().splitlines()
    banners = [line for line in lines if line.startswith("Godot Engine ")]
    need(len(banners) == 1 and banners[0].startswith(f"Godot Engine v{version} - "), "Missing exact Godot banner")
    markers = []
    for line in lines:
        if SHUTDOWN.fullmatch(line):
            continue
        if line.lstrip().startswith(("ERROR", "SCRIPT ERROR", "Parse Error", "Replay failed", "Replay stalled", "FATAL")):
            raise ValueError(f"Unexpected replay error: {line}")
        elif line.startswith("REPLAY "):
            markers.append(line.removeprefix("REPLAY "))
    need(len(markers) == 1, "Expected one terminal REPLAY record")
    result = decode(markers[0])
    need(set(result) in ({"removed", "won"}, {"removed", "won", "unfired_prefix"})
         and type(result["won"]) is bool and isinstance(result["removed"], list), "Malformed REPLAY record")
    counts = result["removed"]
    if "unfired_prefix" in result:
        need(type(result["unfired_prefix"]) is int and result["unfired_prefix"] == 1
             and not counts and not result["won"], "Contradictory early-terminal record")
        outcome = "early_terminal_nonwin"
    else:
        need(len(counts) == 1 and type(counts[0]) is int and 0 <= counts[0] <= 4, "Expected one valid removal count")
        need(not result["won"] or counts[0] >= 3, "Strict win reports below-goal removals")
        outcome = "strict_win" if result["won"] else "complete_nonwin"
    return result, outcome


def native(output, data, receipt, stock):
    sha = stock["sha"]
    stock["empty_godot_window"]()
    receipt["quiet_before_native"] = True
    need(sha(TARGET) == FIXTURE_SHA and vacant(SHADOW) and sha(PROOF) == PROOF_SHA
         and sha(BOX / DRIVER) == data["driver_sha256"], "Installed fixture, proof or replay driver changed")
    receipt["installed_fixture_sha256_before"] = FIXTURE_SHA
    receipt["proof_sha256_before"] = PROOF_SHA
    environ = {key: value for key, value in os.environ.items()
               if key not in ENV_NAMES and not key.startswith(ENV_PREFIXES)}
    command = [data["engine"], "--headless", "--path", data["sandbox"], "--fixed-fps", str(data["fixed_fps"]),
               "-s", "res://" + DRIVER, "--", "9102", str(PROOF)]
    receipt["argv"] = command
    receipt["timeout_s"] = data["timeout_s"]
    log = output / "replay.log"
    with tempfile.TemporaryDirectory(prefix=".full-replay-userdata-", dir=output) as temp:
        userdata = {key: str(Path(temp) / name) for key, name in (
            ("XDG_DATA_HOME", "data"), ("XDG_CONFIG_HOME", "config"), ("XDG_CACHE_HOME", "cache"),
        )}
        for path in userdata.values():
            Path(path).mkdir()
        receipt["user_data_environment"] = userdata
        with log.open("x") as stream:
            try:
                result = subprocess.run(command, env=environ | userdata | OVERRIDES, timeout=data["timeout_s"],
                                        stdout=stream, stderr=subprocess.STDOUT)
                receipt["exit"] = result.returncode
            except subprocess.TimeoutExpired:
                receipt["exit"] = "timeout"
    receipt["user_data_removed"] = all(vacant(Path(path).parent) for path in userdata.values())
    stock["empty_godot_window"]()
    receipt["quiet_after_native"] = True
    receipt["installed_fixture_sha256_after"] = sha(TARGET)
    receipt["proof_sha256_after"] = sha(PROOF)
    need(receipt["installed_fixture_sha256_after"] == FIXTURE_SHA and receipt["proof_sha256_after"] == PROOF_SHA
         and vacant(SHADOW) and receipt["user_data_removed"], "Fixture, proof, shadow or user-data path changed")
    receipt["record"], receipt["outcome"] = classify(log, receipt["exit"], data["engine_version"])


def run(data, stock):
    output = STUDY / "run-1"
    output.mkdir()
    sha, write = stock["sha"], stock["json_write"]
    write(output / "preflight.json", data)
    receipt = {"status": "incomplete", "preflight": data, "exit": None, "environment": OVERRIDES,
               "cleared_environment": [*ENV_PREFIXES, *ENV_NAMES]}
    try:
        archived = output / "fixture.input.json"
        copied = output / "one-aim.json"
        shutil.copyfile(FIXTURE, archived)
        shutil.copyfile(PROOF, copied)
        need(sha(archived) == FIXTURE_SHA and sha(copied) == PROOF_SHA, "Archived inputs differ")
        with stock["install_fixture"](output, archived, TARGET, FIXTURE_SHA):
            native(output, data, receipt, stock)
    except (OSError, ValueError, subprocess.SubprocessError, KeyboardInterrupt) as error:
        receipt["error"] = str(error) or "Interrupted"
    finally:
        try:
            stock["empty_godot_window"]()
            need(vacant(TARGET) and vacant(SHADOW), "Private fixture or shadow remains")
            original_proof = sha(PROOF)
            need(original_proof == PROOF_SHA, "Original proof changed")
            readback = stock["verify_cache"](CACHE_PLAN, data["campaign_index_sha256"])
            need(readback == data["private_files_verified"], "Private parity count changed")
            receipt["cleanup"] = {"fixture_absent": True, "shadow_absent": True, "quiet": True,
                                  "private_files_verified": readback, "original_proof_sha256": original_proof}
            if "error" not in receipt:
                receipt["status"] = "complete"
        except (OSError, ValueError, subprocess.SubprocessError, KeyboardInterrupt) as error:
            receipt["cleanup"] = {"error": str(error) or "Interrupted"}
        receipt["artifact_sha256"] = {path.relative_to(output).as_posix(): sha(path)
                                      for path in sorted(output.rglob("*")) if path.is_file()}
        receipt["log_sha256"] = receipt["artifact_sha256"].get("replay.log")
        if receipt["log_sha256"] is not None:
            receipt["shutdown_warnings"] = [line for line in (output / "replay.log").read_text(errors="replace").splitlines()
                                            if SHUTDOWN.fullmatch(line)]
        write(output / "terminal.json", receipt)
    return 0 if receipt["status"] == "complete" else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("preflight", "run"))
    parser.add_argument("--revision", required=True, help="exact merged #75 commit")
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    try:
        need(hashlib.sha256(STOCK.read_bytes()).hexdigest() == STOCK_SHA, "Stock helper changed")
        stock = runpy.run_path(str(STOCK))
        with lead_lock():
            data = preflight(args.revision, args.manifest_sha256, stock)
            print(json.dumps(data, sort_keys=True), flush=True)
            if args.action == "run":
                signal.signal(signal.SIGTERM, stock["interrupted"])
                raise SystemExit(run(data, stock))
    except (OSError, ValueError, subprocess.SubprocessError, KeyboardInterrupt) as error:
        parser.exit(2, f"Full opener launcher: {error or 'interrupted'}\n")


if __name__ == "__main__":
    main()
