# Held-out Alpine continuation after an early F6 rejection

The separate continuation found a verified full-scene three-star route on both early F6 rejections, with **0/2 primary successes among the two preselected slots and 0/2 among the eligible slots**. Seed 120 won below its intended shot window. Seed 121 won within its window and failed the progress rule after two consecutive shots without a counted removal. Both stock F6 rejections remain the recorded generator outcomes. [Frozen plan](alpine_heldout_f6_shadow/plan.json) · [Evidence ledger](alpine_heldout_f6_shadow/ledger.json)

The study froze seeds 120 and 121 before physics, selecting each seed’s lowest level ID with an accepted ordinary spread replacement. The continuation kept the two selected layouts intact. The earlier audit counted 24 F6 rejections among 35 distinct F5/F6 fixtures, all at the one-spare goal ceiling. This pilot asks whether a stock early-F6 rejection can precede a bounded, independently verified full-scene route in the intended depth window. [Goal-limit audit](generator_goal_limits.md)

## Stock selection and separate calibration

| Slot | F4 endpoint displacement, short / long | Stock profile and simulations | Draft → stock computed goal | Stock first crossing | Target window / cap | Stock outcome |
| --- | --- | --- | --- | ---: | --- | --- |
| 120 / 9109 | 3.46 / 3.46 mm, both pass | `[4, 6, 8, 11]`, 317 | 9 → 10 | 4 | 6–8 / 8 | F6 |
| 121 / 9107 | 2.08 / 2.08 mm, both pass | `[4, 6, 8, 9]`, 485 | 8 → 8 | 3 | 5–7 / 7 | F6 |

Both openings counted four, within F5’s limits of 6.50 and 5.20. The stock benchmark wrote no calibrated fixture and started no solver or replay. The continuation used each stock computed goal. On 120 the separate calibrated copy changed the percent and required count from 75% and 9 to 90% and 10 using the stock percent rule. On 121 the calibrated bytes matched the raw fixture. Both stock profile logs report a Jolt job-limit warning. [120 raw and calibration](alpine_heldout_f6_shadow/120/calibration.json) · [121 raw and calibration](alpine_heldout_f6_shadow/121/calibration.json) · [120 stock profile](alpine_heldout_f6_shadow/120/stock/profile.log) · [121 stock profile](alpine_heldout_f6_shadow/121/stock/profile.log)

## Exact continuations

The shadow policy first used the stock downstream lite solver and independent exact replay with F8 progress. Only a passing lite replay could reach full. The full width-first policy scheduled `1×1`, `3×1` and `3×5` in that order. It stopped at its first independently verified three-star route. A primary success required that route’s exact replay depth in the frozen window, opening count at most 65% of the computed goal and no two successive zero-progress shots. Reached-stage search simulations and independent replay prefixes are separate costs.

| Slot | Lite exact replay / search simulations | Full first verified exact replay / search simulations | Primary |
| --- | --- | --- | --- |
| 120 / 9109 | `[4, 7, 10]`, three stars, 608 | `[3, 5, 8, 10]`, three stars at 1×1, 68 | No, four shots fell below 6–8 |
| 121 / 9107 | `[4, 6, 8]`, three stars, 833 | `[2, 2, 2, 4, 5, 8]`, three stars at 1×1, 163 | No, shots two and three made no progress |

Both lite routes passed the independent replay and F8 progress checks. Both first verified full routes met the 65% opening bound on their exact sequences. On 120 the full replay passed progress and ended at shot four. On 121 its prefix counts stayed at two through shot three, so the full verifier recorded a strict win and an F8 failure. The first-verified-win stop left the wider stages unreached in both cases. The policy used 1,441 lite and 231 full search simulations, with six lite and ten full independent replay prefixes. The two lite solve logs and the 120 full solve log also report the Jolt job-limit warning. [120 full verification](alpine_heldout_f6_shadow/120/full/verification.json) · [121 full verification](alpine_heldout_f6_shadow/121/full/verification.json)

These two slots show separate reasons a verified full win can fail the pilot’s combined criterion. The policy stopped on those first verified routes. Other full-scene routes and minimum winning depth were outside the declared search. The 65% comparison describes each exact opening. It does not bound other full-scene openings or change the stock gate. [Stock readback](alpine_heldout_f6_shadow/stock-verification.json) · [Continuation readback](alpine_heldout_f6_shadow/shadow-verification.json)

A separate trial on 121/9107 tested a width-first policy that continues past a verified win when its exact replay misses the depth, opening or progress checks. [Route qualification follow-up](alpine_121_9107_target_depth.md)

## Reproduction

The generator and runtime pin is `684a1dcf915fa4d42b458cc565dd855339be6238`. The stock and continuation invocations used `146648fdc0bb7046f2fda2dc651f4ddf1dfe2efc` and `fb4063b16d571966dc9ba88a9320e677f2e24bd8`, respectively. Both match that pin outside `docs/`. Both used headless Linux/Jolt and Godot `4.6.stable.official.89cea1439` at fixed 60 FPS. The commands regenerate both full chapters with the canonical targeted benchmark and keep its results separate from the calibrated continuation. [Archive checksums](alpine_heldout_f6_shadow/SHA256SUMS)

Run `python3 -B docs/verification/alpine_heldout_f6_shadow/readback.py` from the report checkout to verify the archived evidence offline. For fresh native measurement, run from that checkout with the pinned Linux Godot binary on `PATH` and no other Godot process running. The check compares profile counts independent of elapsed seconds and validates the exact calibrated bytes. The continuation prints the measured facts again and keeps its output in a temporary directory.

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
archive="$repo/docs/verification/alpine_heldout_f6_shadow"
study=$(mktemp -d)
engine=$(readlink -f "$(command -v godot)")
(cd "$archive" && sha256sum -c SHA256SUMS)
test "$("$engine" --version)" = 4.6.stable.official.89cea1439
printf '%s  %s\n' 9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898 \
  "$engine" | sha256sum -c -
git -C "$repo" worktree add --detach "$study/source" 684a1dcf915fa4d42b458cc565dd855339be6238
cd "$study/source"
mkdir -p /tmp/ssbox
box=$(mktemp -d /tmp/ssbox/heldout-f6-shadow-XXXXXXXX)
tools/sandbox.sh "${box##*/}" import

env -u PYTHONOPTIMIZE python3 -B - "$archive" "$study" "$box" "$engine" <<'PY'
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile

archive, study, box, engine = map(Path, sys.argv[1:])
repo = Path.cwd()
staged = repo / "tools/verification/staged_full_solver.py"
helpers = runpy.run_path(str(staged))
prefixes = ("SOLVE_", "LAB_", "SS_", "UI_", "SNACK_", "GODOT_")
environment = {
    key: value for key, value in os.environ.items()
    if key != "PROFILE_LEFT" and not key.startswith(prefixes)
}

def read(path):
    return json.loads(path.read_bytes())

def vacant(path):
    return not path.exists() and not path.is_symlink()

def invoke(argv, log, env, timeout=1200):
    with log.open("x") as stream:
        return subprocess.run(argv, env=env, stdout=stream, stderr=subprocess.STDOUT,
                              timeout=timeout).returncode

def native(level, script, args, log, env):
    code = invoke([str(engine), "--headless", "--path", str(box), "--fixed-fps", "60",
                   "-s", script, "--", str(level), *map(str, args)], log, env)
    text = log.read_text()
    helpers["check_native_errors"](text)
    assert text.startswith("Godot Engine v4.6.stable.official.89cea1439 ")
    return code

def proof_check(mode, target, fixture, proof, replay, out, env):
    audit = out / f"verify-{mode}.json"
    code = invoke([sys.executable, "-B", str(archive / "check.py"), "--repo", str(repo),
                   "--fixture", str(fixture), "--proof", str(proof), "--log", str(replay),
                   "--mode", mode, "--target", str(target), "--native-exit", "0"], audit, env)
    assert code in (0, 1)
    result = read(audit)
    assert (code == 0) == (result["strict_win"] and result["passes_f8"] is True)
    return code, result

def continuation(seed, level, target, out, env):
    evidence = archive / str(seed)
    stock = out / "stock"
    assert invoke([sys.executable, "-B", "tools/gameplay/gen/alpine_lab.py",
                   "--seed", str(seed), "--grammar", "spread", "--benchmark", "--level",
                   str(level), "--sandbox", f"f6-stock-{study.name}", "--out", str(stock)],
                  out / "stock.log", env, 7 * 1200 + 60) == 0
    subprocess.run(["sha256sum", "-c", str(evidence / "chapter.sha256")], cwd=stock, check=True)
    name = f"level_{level}.json"
    assert (stock / name).read_bytes() == (evidence / "raw.json").read_bytes()
    receipt = stock / str(level)
    assert read(receipt / "result.json") == read(evidence / "stock/result.json")
    assert read(stock / "run.json") == read(evidence / "stock/run.json")
    assert {path.name for path in receipt.iterdir()} == {
        "result.json", "profile.log", "settle.log", "settle20.log"
    }
    for log in ("settle.log", "settle20.log"):
        assert (receipt / log).read_bytes() == (evidence / "stock" / log).read_bytes()
    def profile_line(path):
        match = re.search(r"removed-after-shot=(\[[^]]*\])\s+\((\d+) sims,", path.read_text())
        assert match
        return json.loads(match[1]), int(match[2])
    assert profile_line(receipt / "profile.log") == profile_line(evidence / "stock/profile.log")

    cal = out / "calibrated"
    raw_hash = sha256((evidence / "raw.json").read_bytes()).hexdigest()
    assert invoke([sys.executable, "-B", str(archive / "calibrate.py"), "--repo", str(repo),
                   "--benchmark", str(stock), "--out", str(cal), "--seed", str(seed),
                   "--level", str(level), "--raw-sha256", raw_hash], out / "calibrate.log", env, 60) == 0
    fixture = cal / name
    archived_cal = evidence / "calibrated.json"
    if not archived_cal.is_file():
        archived_cal = evidence / "raw.json"
    assert fixture.read_bytes() == archived_cal.read_bytes()
    installed = box / "tests/gameplay/levels" / name
    shadow = box / "data/levels" / name
    assert vacant(installed) and vacant(shadow)
    try:
        installed.write_bytes(fixture.read_bytes())
        lite = out / "lite"
        lite.mkdir()
        proof = lite / f"solution_{level}.json"
        code = native(level, "res://tests/gameplay/slow_solvability.gd",
                      [level, lite], lite / "solve.log", env)
        search, proof_sha = helpers["read_search"](proof, level, read(fixture)["stars"]["three_star_max_shots"])
        assert search["required"] == read(fixture)["goal"]["required"]
        if code == 1:
            assert not search["solved"] and f"FAIL level {level} no solution within " in (lite / "solve.log").read_text()
            return {"lite": "F7_miss", "full": "unreached", "primary": False}
        assert code == 0 and search["solved"] and search["stars"] == 3
        replay = lite / "replay.log"
        assert native(level, "res://tools/gameplay/gen/replay_progress.gd", [proof], replay, env) == 0
        assert sha256(proof.read_bytes()).hexdigest() == proof_sha
        code, verified = proof_check("lite", target, fixture, proof, replay, out, env)
        if code == 1:
            return {"lite": verified, "full": "unreached", "primary": False}
        assert verified["strict_win"] and verified["passes_f8"]
        full = out / "width-first"
        code = invoke([sys.executable, "-B", str(staged), "--fixture", str(fixture), "--sandbox",
                       str(box), "--out", str(full), "--strategy", "width-first",
                       "--stage-timeout", "1200"], out / "width-first.log", env, 7 * 1200 + 60)
        summary = read(full / "summary.json")
        if code == 1:
            assert summary["status"] == "exhausted"
            return {"lite": verified, "full": "exhausted", "primary": False}
        assert code == 0 and summary["status"] == "verified_win"
        last = summary["stages"][-1]
        stage = full / f"beam{last['beam']}-offset{last['offsets']}"
        replay_code, result = proof_check("full", target, fixture,
                                          stage / f"solution_{level}.json", stage / "replay.log", out, env)
        assert replay_code in (0, 1) and result["strict_win"]
        assert result["replay"] == last["replay"]
        primary = result["in_window_and_f8"] and result["full_route_opening"]["passes_f5_opening_rule"]
        return {"lite": verified, "lite_search_sims": search["sims"], "full": result,
                "full_search_sims": summary["search_simulations"], "primary": primary}
    finally:
        try:
            assert installed.read_bytes() == fixture.read_bytes() and vacant(shadow)
        finally:
            installed.unlink(missing_ok=True)

results = {}
for seed, level, target in ((120, 9109, 7), (121, 9107, 6)):
    out = study / str(seed)
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix=".userdata-", dir=out) as home:
        env = environment.copy()
        for key, name in (("XDG_DATA_HOME", "data"), ("XDG_CONFIG_HOME", "config"),
                          ("XDG_CACHE_HOME", "cache")):
            path = Path(home) / name
            path.mkdir()
            env[key] = str(path)
        results[seed] = continuation(seed, level, target, out, env)
    print(json.dumps(results[seed], indent=2))
print(f"Primary successes: {sum(row['primary'] for row in results.values())}/{len(results)}")
print(study)
PY
```
