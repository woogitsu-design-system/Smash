# Verify or reproduce the #104 Alpine preservation controls

The read-only checker verifies the exact measured source tree, both fixture inputs, all 46 frozen Git references and the original launcher inputs. It reruns the archived independent audit over the raw reports, proofs and replay logs, reading the archived files through their relative paths.

```bash
repo=/absolute/path/to/Snack-smash
archive=/absolute/path/to/this/archive
(cd "$archive" && sha256sum -c SHA256SUMS)
python3 -B "$archive/reproduce.py" --repo "$repo" --verify-only
```

Offline verification requires Python 3.11+ and a clone with the #102 and #103 commits. Add `--godot "$godot"` to check the pinned executable SHA-256 without launching it. This archive uses the exact #102 portable execution helper and overlay bytes from Git.

## Run the four fresh native arms

Use official Linux x86-64 Godot 4.6 build `89cea1439` with the executable SHA-256 in [the plan](inputs/plan.json). Choose an unused absolute output path outside the checkout with enough space for a new project and import. Keep other Godot workloads idle throughout the native run. The reproduction extracts one private project from exact revision `c3d9146c291d50b47469e59a3337dbc3e67922e2` and imports it once. The measured capture instead verified a pre-existing import of that same tree. Every phase gets fresh private XDG data, cache and configuration.

```bash
godot=/absolute/path/to/Godot_v4.6-stable_linux.x86_64
new=/absolute/path/to/new-prefix-controls
python3 -B "$archive/reproduce.py" --repo "$repo" --godot "$godot" --out "$new"
```

The arm order is 110/9111 ON → OFF, then 111/9105 OFF → ON. Every search uses the same common driver and a fresh process, with a 900-second timeout. Each valid provisional proof receives one unchanged stock full-scene all-prefix replay with the exact ordered aims in a fresh process, within 600 seconds. A bounded miss skips replay. The search overlay comes out before replay. Both modes use identical final qualification criteria. The temporary project and per-process data directories are removed on exit.

The fresh terminal records all four planned slots, their proof and prefix observations where present, and comparisons with the archival results. Exit 0 means the four arms completed. Exit 2 means the pair comparison is incomplete. Outcome equality with the archive is recorded separately from completion. See the [archived independent audit](audit.stdout.json) and [the frozen method](inputs/method.md) for the controls and stop rules.
