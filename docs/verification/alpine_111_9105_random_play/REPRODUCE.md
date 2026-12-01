# Reproduce the Alpine 111/9105 F9 diagnostic

## Verify the archived run offline

Run these commands from this archive directory with Bash, Python 3.11+ and GNU coreutils.

```bash
set -euo pipefail
sha256sum --check SHA256SUMS
f9_check=$(mktemp -d)
trap 'rm -rf -- "$f9_check"' EXIT
tar -xzf receipt.tar.gz -C "$f9_check"
(cd "$f9_check" && sha256sum --check SHA256SUMS)

f9_log_sha=3184f56446e7bdf47c32941910563c2df7782719915f939100ef8e78292cf552
f9_exit=$(python3 -B -c '
import json, sys
with open(sys.argv[1]) as stream:
    receipt = json.load(stream)
if not receipt["executable_started"]:
    sys.exit("Diagnostic process did not start")
print("timeout" if receipt["timed_out"] else receipt["returncode"])
' "$f9_check/f9.exit.json")
python3 -B validate.py --log "$f9_check/f9.log" --log-sha256 "$f9_log_sha" \
    --exit "$f9_exit" --fixture "$f9_check/level_9105.json" \
    --catalog "$f9_check/products.json" > "$f9_check/validation.recomputed.json"
cmp validation.json "$f9_check/validation.recomputed.json"
python3 -B rng-check.py "$f9_check/f9.log" > "$f9_check/rng.recomputed.txt"
cmp rng-validation.txt "$f9_check/rng.recomputed.txt"
```

The validator's zero exit indicates a valid completed sample. Read its `passed` field for the F9 verdict. The RNG check verifies both draws per shot conditional on the logged ordered rosters. Both checks use the archived bytes and require no Godot installation.

## Optional native reproduction

Use a quiet Linux x86-64 host with space in `/dev/shm`. The measured launcher expects the clean repository at `/workspace/work/Snack-smash` and the Linux toolchain at `/workspace/work/toolchain`. The repository must contain source commit `bdaf20bbe3b4b22994d1a67bda8059b60c8ae199` with tree `d3e879833558b6a3d2e33be81075865b0e28c0e6`. The launcher exports that commit from Git.

Place Godot `4.6.stable.official.89cea1439` at `bin/Godot_v4.6-stable_linux.x86_64` within the toolchain. The required binary SHA-256 is `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`. The launcher sets the toolchain's `deb/usr/lib/x86_64-linux-gnu` library path and starts both processes with explicit environments.

If those absolute prefixes are unavailable, copy `run.sh` and `trace_v2.gd` together into a private directory. Edit only the `repo=` and `toolchain=` locator assignments in the copy, keeping the archived script intact. Record the adapted launcher digest in the fresh receipt. Its source, engine and driver checks still apply.

```bash
f9_launch=./run.sh  # Or the private copy with adjusted locators.
f9_scratch=$(mktemp -d /dev/shm/f9-reproduction.XXXXXXXX)
bash "$f9_launch" --preflight "$f9_scratch/preflight"
bash "$f9_launch" --run "$f9_scratch/native"
(cd "$f9_scratch/native" && sha256sum --check SHA256SUMS)
```

The preflight makes no Godot calls. The formal command imports a fresh private project and runs one stock lite diagnostic at fixed 60 FPS. Import and diagnostic use distinct fresh XDG trees. The launcher checks the stock index and both campaign paths for shadows, then stages the SHA-256-pinned fixture only at `tests/gameplay/levels/level_9105.json`. The driver checks that this lab path resolves before running the ordered seeds 1–20. Temporary project and XDG trees are removed while the receipt remains.

Use the same offline validator and RNG command on the fresh receipt with its own log hash and native exit. Keep any incomplete receipt and stop after the one formal invocation. The archived and fresh outputs are separate measurements.
