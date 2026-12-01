# Reproduce the Alpine 121/9107 prefix experiment

Use Linux, Python 3, Git, tar and the pinned Godot build on `PATH`. Keep other Godot workloads idle. `reproduce.py` verifies the frozen plan, command templates, measured overlay scripts, exact fixture, prior 3×1 comparison, current source tree and engine binary before invoking Godot. It materializes the pinned project from Git into a new private directory. Each import, search and replay uses separate temporary XDG data, configuration and cache directories.

From a checkout containing this archive, verify bytes without starting Godot, then reproduce the one search and its conditional stock replay.

```bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
archive="$repo/docs/verification/alpine_121_9107_prefix_search"
(cd "$archive" && sha256sum -c SHA256SUMS)
python3 -B "$archive/reproduce.py" --repo "$repo" --verify-only
work=$(mktemp -d)
python3 -B "$archive/reproduce.py" --repo "$repo" --out "$work/fresh-search"
```

In the same shell, use `--archived-replay-only` to test just the archived exact five-aim proof in a separate output directory under `$work`. This uses the same pinned fixture, runs the unchanged stock full-scene replay driver and skips the search overlay. The command performs one replay process with a 600-second bound.

```bash
python3 -B "$archive/reproduce.py" --repo "$repo" --out "$work/archived-replay" --archived-replay-only
```

The completed archived attempt found a provisional `[2,5,7,7,8]` route and the independent replay confirmed the same counts, an in-window three-star win, a two-removal opening and one isolated stalled shot. The reproducer records the fresh verdict and compares its classification, exact aim words and cumulative counts with `audit.stdout.json` in `terminal.json`. Any observed divergence remains visible. A new search can return a different route or exhaust its bounds. The reproducer keeps fresh logs, proofs and the private project while removing its temporary fixture and scratch overlay files. Exit 0 denotes an independently qualified route, exit 1 denotes bounded exhaustion or a valid nonqualifying replay, and exit 2 denotes incomplete verification or execution.
