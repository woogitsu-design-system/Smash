# Recorded 121/9107 prefix-search attempt

`inputs/` preserves the scientific freeze and commands. `launch/` preserves the measured Python launcher, its two temporary GDScript resources, the launcher helpers and the independently authored readback tool. These source copies retain their original bytes and are included as provenance. The original freeze and launcher manifests refer to their capture layout. `ledger.json` maps the launcher files into this archive and pins stock source against its exact Git revision.

`run/` preserves every file sealed by the native terminal, along with the terminal receipt itself. The recorded absolute paths and temporary user-data names are execution provenance. `audit.stdout.json`, when present, is the independent checker output for the original measured run. Consult `ledger.json` for its exit and semantic acceptance. An incomplete result remains incomplete even if all surviving files pass digest checks.

The archive does not duplicate the installed project, imported cache, official Godot binary or prior tracked evidence. The binary and earlier evidence are still pinned by `inputs/evidence.sha256`, and the earlier tracked artifacts remain in their original verification archive. Temporary user-data caches remain excluded once restoration is verified. The pre-run parser log and duplicate console preflight were outside the sealed native evidence. The in-run preflight is present.

From this directory, `sha256sum -c SHA256SUMS` verifies archive bytes. The portable verifier and reproduction commands use these preserved inputs in a fresh checkout. [Reproduction and offline verification](REPRODUCE.md)
