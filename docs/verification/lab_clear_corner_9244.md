# Clear Corner 9244 protection comparison

The private Alpine fixture put a protected red jam jar behind the inner side of a wide cookie box. Both Normal openings selected the same box. The fixed **left-high** shot credited p01 and kept the jar intact, but disqualified the planned continuation. The fixed **right-low** shot credited p01 and lost the jar. The fixture remained unindexed.

Both 210- and 1,200-tick strict checks passed at 0.00 mm maximum displacement and 0.00° tilt. The two fresh stock Full HUD worlds had four initial rounds and quota 2. Both passed the five stock sight rays and live cast to p01. The left-high word `bd23d70a3f947ae13eeb851f` fired at frame 24, reported p01 at frame 34 and credited it without destruction at frame 84. At READY 1/2 frame 90, the dented box still had a collider and the protected jar was live and undamaged. The jar had moved 191.4 mm, with 194.7 mm peak translation and 39.43° peak angular change, failing the 3 mm/1° guard. No p03 aim fired.

The right-low word `3e91eb853f83d70a3eeb851f` fired at frame 114 and reported p01 at frame 124. Projectile entry into p02, jar destruction and protected loss all registered at frame 128. The tracker-gone sample followed at frame 129. P01 scored at frame 172, and the level returned DEFEAT 1/2 at verdict frame 181 with three rounds left. P03 remained intact and uncredited in both arms. The left-high log contains no projectile entry into p02, so the recorded signals alone leave the disturbance's contact chain unresolved.

The four stages exited zero. Scope 1,189 verified blobs, fixture overlay and runtime removed. The stock shutdown reported ObjectDB and 14-resource diagnostics. The [portable receipts](lab_clear_corner_9244/full-receipts.tar.gz) have SHA-256 `7cedb17a6c6e4e1776bb126543c2d8bcbd42d0f522872c4cb6b0dea5ab4f051b`. The original stop and raw data reproduce offline from the pinned source object `0da66ba6d29b5ae2523e7e9f51770e89ad7ce2b2`.

```sh
set -eu
repo="$PWD"
work="$(mktemp -d)"
tar -xzf "$repo/docs/verification/lab_clear_corner_9244/full-receipts.tar.gz" -C "$work"
(
  cd "$work"
  sha256sum -c SHA256SUMS
  mkdir frozen
  tar -xzf frozen-tape.tar.gz -C frozen
  python3 -B frozen/run.py readback --repo "$repo" --receipts "$PWD/receipts" \
    --manifest-sha256 ae7b933ecc751a915e6a2d55e384a51348129eec342b877826d9379d28432005 > derived.json
  cmp READBACK.json derived.json
)
```
