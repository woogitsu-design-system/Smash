# Recorded matched 120/9109 experiment

`inputs/` preserves the scientific freeze, command templates, case declaration and exact calibrated fixture. `launch/` preserves the measured Python launcher, the native scripts temporarily installed for the prefix arm, the reused launcher helpers and the independently authored readback tool. These source copies retain their original bytes for provenance. The original freeze and launcher manifests refer to their capture layout. `ledger.json` maps the launcher files into this archive and pins stock source against its exact Git revision.

The original link in `inputs/outline.md` is relative to the capture workspace. Its repository target is the [held-out F6 continuation plan](../alpine_heldout_f6_shadow/plan.json).

`run/` preserves every file sealed by the native terminal, along with the terminal receipt itself. Its absolute paths and temporary user-data names are execution provenance. `audit.stdout.json` records the independent checker output for the original measured run. Consult `ledger.json` for its exit and pair verdict. A partial or blocked arm keeps the fixed denominator of one and cannot qualify the pair.

The archive excludes duplicate console preflight captures, parse-only logs, the installed project, imported resources, temporary user-data caches and the official Godot binary. The actual in-run preflight is present. `inputs/evidence.sha256` pins the binary and exact prior tracked archives without storing duplicate blobs. `inputs/source.sha256` pins the unchanged stock scripts and related inputs.

From this directory, `sha256sum -c SHA256SUMS` verifies the archive bytes. The portable verifier and reproduction commands use these preserved inputs in a fresh checkout. [Reproduction and offline verification](REPRODUCE.md)
