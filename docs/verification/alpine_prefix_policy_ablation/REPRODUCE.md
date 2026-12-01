# Verify or reproduce the same-driver Alpine prefix comparison

The read-only checker verifies the exact source tree, both fixture inputs, all 56 frozen references, and the original launcher and native receipts. It reruns the archived independent audit over the raw reports, proofs and replay logs. The original host's paths are treated as recorded identifiers and the content is read from this archive and Git. The reviewed #101 commit and merged commit share an exact tree, so the merged Git revision supplies the pinned blobs if the review commit is unavailable.

```bash
repo=/absolute/path/to/Snack-smash
archive=/absolute/path/to/this/archive
(cd "$archive" && sha256sum -c SHA256SUMS)
python3 -B "$archive/reproduce.py" --repo "$repo" --verify-only
```

This check needs Python 3.11+ and Git. Add `--godot "$godot"` to hash the exact executable as part of the offline check.

## Run the four fresh native arms

Use official Linux x86-64 Godot 4.6 build `89cea1439` with the executable SHA-256 in [the plan](inputs/plan.json). Choose an unused absolute output path outside the checkout with enough space for a new project and import. Keep other Godot workloads idle throughout the run. The reproduction extracts one private project from exact revision `3fd80e9d41bb2cf69320cc648f12d00147f43248` and imports it once. The measured capture instead checked a pre-existing import of that same tree. Every phase gets fresh private XDG data, cache and configuration.

```bash
godot=/absolute/path/to/Godot_v4.6-stable_linux.x86_64
new=/absolute/path/to/new-prefix-comparison
python3 -B "$archive/reproduce.py" --repo "$repo" --godot "$godot" --out "$new"
```

The arm order is 105/9103 OFF → ON, then 109/9105 ON → OFF. The exact two GDScript overlays provide the common search driver in all four arms. It gets 900 seconds for each search. Each valid provisional proof, including an OFF winner below the window, receives one fresh unchanged stock full-scene all-prefix replay within 600 seconds. A bounded miss seals its counters and skips replay. The search overlay comes out before replay. Both OFF and ON apply the same qualification criteria to the fresh count sequence. The temporary project and per-process data directories are removed when the command closes.

The fresh terminal records all planned arm slots, proof and prefix observations where present, and comparisons with the archival results. Exit 0 means the four arms completed. Exit 2 means the pair comparison is incomplete. Native result equality with the archive is reported as an observation. See the [archived independent audit](audit.stdout.json) for the recorded evidence and [the method](inputs/method.md) for precise qualification and stop rules.
