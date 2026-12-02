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

## Finish from the shifted jar pose

The same left-high Normal shot repeated p01 first at frame 34, p01 fall-credit at frame 84 and READY 1/2 at frame 90. The protected jar reproduced its displaced pose and its 194.7 mm peak movement and 39.43° peak turn. The original READY guard used the authored start pose. The follow-up compared against the observed shifted pose and ran the live five-ray and padded sphere checks there.

The second Normal word `bf1c28f63f8ccccdbdcccccd` fired at frame 90, reported p03 first at frame 103 and credited only p03 at frame 141. Stock Full returned 3★ at 2/2 on frame 156, with two rounds left. P02 remained active, intact and protected, with zero further translation or angle change in the recorded samples. The separate right-low defeat is the earlier measured branch. [Full receipts with raw reproduction instructions](lab_clear_corner_9244/shifted-full-receipts.tar.gz)

The pinned runtime was `48687089a7f895e2fb26b3007a647e3bf8b50a71`. The two native stages exited zero, with the original strict windows authenticated from their raw records. The portable SHA-256 is `a10e2492a27706fdc74a393179995c973635b12da58289595cd1b6dbe58f6e48` and the derived terminal SHA-256 is `07a7299a9a8554a8b539956e78089a441b701d8313cf7d1d2dbe2398804e2e9b`.
