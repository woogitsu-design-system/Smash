# Verify or reproduce the 120/9109 matched pair

The archive records Linux Godot 4.6 at revision `9234ddc919f3f8c0320a18cb496abcb2401d75b9`. It includes the original native logs, proof bytes and independent readback. The read-only check below uses the archived verifier's parsers to recompute both arm results directly from those bytes. It also checks the terminal inventory, scientific freeze, all launcher inputs, Git runtime identity and historical evidence. It does not import a project or start Godot. Add `--godot "$godot"` to check the pinned executable's bytes offline.

```bash
repo=/absolute/path/to/Snack-smash
archive="$repo/docs/verification/alpine_120_9109_matched_prefix_transfer"
(cd "$archive" && sha256sum -c SHA256SUMS)
python3 -B "$archive/reproduce.py" --repo "$repo" --verify-only
```

Fresh reproduction requires Python 3.9 or later, Git, tar, ps and the exact official Linux executable identified in [the plan](inputs/plan.json). Choose an unused absolute output path outside the checkout with space for a fresh import. Keep other Godot workloads idle throughout the native run. The runner extracts the exact recorded commit in a temporary project under that output, with private XDG data, cache and configuration for every process. It saves logs and receipts and removes its temporary project when the run closes.

```bash
godot=/absolute/path/to/Godot_v4.6-stable_linux.x86_64
new=/absolute/path/to/new-matched-pair
python3 -B "$archive/reproduce.py" --repo "$repo" --godot "$godot" --out "$new"
```

The measured capture reused a checked private project cache. This reproduction imports a fresh archive of the same committed tree. It runs the stock and prefix 3×1 searches serially with the [frozen commands](inputs/commands.json) and identical calibrated fixture bytes. Each search has 900 seconds. A valid winning search proof triggers exactly one fresh stock full-scene replay within 600 seconds. A bounded miss ends that arm. The prefix overlay is removed before stock replay. The runner preserves exact aim order and retains the provisional observations separately from those of the independent replay.

The [ledger](ledger.json) and [independent readback](audit.stdout.json) describe the recorded result. The fresh `terminal.json` reports both classifications, exact-aim comparison and prefix counts if available. A complete pair exits 0 regardless of classification. An incomplete pair exits 2 and preserves available logs. Reproduction compares fresh output to the archived observations without making outcome equality an acceptance gate.
