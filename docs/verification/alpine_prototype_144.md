# Private Alpine prototype 144 · Trestle Break

Trestle Break won two independent stock replays at private ID 144. The Full route cleared [6,9] and the Lite route cleared [6,10]. Both earned 3★ in two Normal shots with nine rounds left. The fixture changes only the ID of the measured 9118 donor. It uses the existing Alpine scene and a quota of nine out of ten eligible ice pieces. The campaign index remained 1–140. [Original 9118 donor and routes](alpine_9118_trestle_break.md)

| Mode and shot | Exact big-endian float32 XYZ | First report | New credit order |
| --- | --- | --- | --- |
| Full 1 | `be99999a3f7fffff3f23d70a` | p08 at +9 ticks | p06, p07, p01, p04, p02, p05 |
| Full 2 | `3eae4ec03f7fffc8bf437452` | p09 at +9 | p10, p08, p03 |
| Lite 1 | `bed70a3e3f7fffff3f23d70a` | p08 at +9 | p06, p01, p07, p02, p04, p05 |
| Lite 2 | `3ed065323f7fff65bf2ae432` | p09 at +9 | p10, p08, p03, p09 |

The opening credit membership matched across the two distinct routes. At the Full victory boundary, p09 was damaged, live and collidable, and had no credit. At the Lite boundary it was also damaged and collidable. The tracker credited it at +150 ticks on shot two without destruction. Lite reached the recorded final boundary at +151.

Both stock strict no-shot windows passed at 0.13 mm maximum displacement and 0.00° tilt, with zero damage and removals. The native content key was `b543c6b1ee3b980a` under physics `a143328fb2b1068f`. Both runs used `profile: null`. The disposable root Profile’s save and ledger hashes matched before and after, with zero reward callbacks. Import, the strict stages and the observer exited zero. The archive retains the observer’s ObjectDB and 14-resource shutdown diagnostics. [Exact inputs and raw receipts](alpine_prototypes_141_145/level_144-receipts.tar.gz)

## Offline readback

From the repository root, verify the archive and reproduce its result with the pinned Git object available.

```bash
bash -euo pipefail <<'SH'
repo="$PWD"
archive="$repo/docs/verification/alpine_prototypes_141_145/level_144-receipts.tar.gz"
printf '%s  %s\n' 3e0951dcf0d4b23efe9cf0a53b933004c025512a8620b071c86c4929493323f0 "$archive" | sha256sum -c -
out=$(mktemp -d)
tar -xzf "$archive" -C "$out"
cd "$out"
sha256sum -c SHA256SUMS
mkdir frozen
tar -xzf frozen-tape.tar.gz -C frozen
python3 -B frozen/run.py readback --repo "$repo" --receipts "$PWD/receipts" \
  --manifest-sha256 acbc676e97cadeb1f5afe3c1f75c5270bb7523d6aed63e8ebbad10facfd37178 | cmp - READBACK.json
SH
```
