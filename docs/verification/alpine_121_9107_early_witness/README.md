# Verify or reproduce the 121/9107 early-win witness

This archive keeps the [frozen method](method.md), the exact fixture and four-aim proof, the native #105 trace and route, the historical #97/#98 comparator bytes and the [original #106 replay terminal](run/terminal.json). The original capture produced one fresh stock replay on the calibrated fixture. The four counted removal prefixes were `[2,5,7,8]`, with the goal first reached at shot four and all four aims fired. This is a strict three-star win below the frozen 5–7 shot window.

## Verify offline

Use Python 3.11+ and a clone with the measured #105 commit and its history.

```bash
repo=/absolute/path/to/Snack-smash
archive="$repo/docs/verification/alpine_121_9107_early_witness"
(cd "$archive" && sha256sum -c SHA256SUMS)
python3 -B "$archive/reproduce.py" --repo "$repo" --verify-only
```

The check binds the frozen source, proof and evidence to the exact Git tree and launcher manifest, reads the trace and the comparator records, and recomputes the original classification from its sealed stock replay log. It uses no native process. Add `--godot "$godot"` to hash the pinned executable offline. The original host launcher's identity is preserved in [launcher.sha256](launcher.sha256). The portable replay below uses the unchanged stock script from Git.

## Optional fresh replay

Use the exact official Linux x86-64 Godot 4.6 build `89cea1439` pinned by the [plan](plan.json). Choose an unused absolute output directory outside the checkout with enough space for a private project and import. Keep other Godot workloads idle.

```bash
godot=/absolute/path/to/Godot_v4.6-stable_linux.x86_64
new=/absolute/path/to/new-witness-replay
python3 -B "$archive/reproduce.py" --repo "$repo" --godot "$godot" --out "$new"
```

The command extracts exact revision `82360685664437fa4de3a659f11354b85d70ccd7` in a temporary project and imports it once. The original capture used an already imported private project from that tree. Each native phase uses fresh private XDG data, cache and configuration. The sole replay uses the exact frozen aim order, `SOLVE_REAL=1`, fixed 60 fps and a 600-second timeout. The command keeps raw logs, exact fixture and proof, and a fresh terminal. Any difference from the archived count sequence is recorded. The temporary project and per-process data directories are removed on exit.
