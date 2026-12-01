# Customs Marker, a protected-bottle Alpine lab

Customs Marker 9117 is a verified lab candidate. The same three exact aims earned three stars in lite and full scenery, with counted prefixes `[3, 5, 6]` in both. A separate HUD-on shot aimed directly at the protected bottle triggered defeat with nine rounds remaining.

A follow-up tested four fixed two-centimeter aim shifts. Two still earned three stars, and the two short routes finished with the bottle intact. [Aim-offset comparison](alpine_9117_aim_offsets.md) · [Forward Mobile opening capture](alpine_authored_opening_visual_review.md)

## Authored layout and checks

The fixture has 13 products and requires six of seven orange jars. A grounded, uncounted cola bottle `p01` marks the foreground center. The board grants ten rounds with 5/8-shot star limits. The authored rebuild matched the fixture and passed stock placement validation. In the 9:16 stock projected-box model, `p01` and near-flank jars `p02/p03` were fully exposed. The least visible counted jar retained a 0.580 visible fraction. Approximate center rays to the mid-flank jars first met the nearer jars on the same side.

Both stock strict stability checks recorded **0.07 mm** maximum endpoint displacement, zero damage and zero removals after 210 and 1,200 ticks. At the start of the full-scene wrong-shot control, the HUD showed a shield chip, “Keep it on the table!” and a single marker tracking the bottle. The normal shot at `(0.0, 1.11, 0.64)` m first reported contact with `p01` nine physics frames after launch. The tracker emitted its only `protected_lost("p01")` on the same frame. The board later entered DEFEAT with one shot used, nine left, zero credited jars and zero stars. The HUD showed the broken shield and the protected-item reason. [Stability and wrong-shot receipts](alpine_9117_customs_marker/receipts.tar.gz)

## Bounded searches and exact transfer

| Stage | Fixed search or proof | Measured result |
| --- | --- | --- |
| Primary lite search and independent replay | Beam 3, five aims per body, five-shot cap | Three-star route in 328 simulations. Replay `[3, 5, 6]` in three shots. |
| Primary full search | Beam 1, one aim per body, five-shot cap | Bounded miss. Best 5/6 in 57 simulations. |
| Separate full transfer | The exact three lite aims, HUD off | Three stars in three shots. Replay `[3, 5, 6]`. |

The primary reused the verified strict receipts for the same fixture, source and engine. The full search miss is the outcome of that fixed center-aim search. The later transfer independently verified the stored lite route on the original quota, ammunition and protection. It passed on its first scheduled replay, so the conditional wider full search was never launched. The lite and full wins preserve `p01` because stock checks protected loss before awarding victory. The stored aims lie nearest the authored red jar `p13`, then the cookie box `p06` twice. These are geometric comparisons against the authored centers. The stock replay records the removal prefixes and victory. First contact on the winning route and shorter routes remain unmeasured. Stock generator F9 excludes protected fixtures. [Primary stock search and proof](alpine_9117_customs_marker/route-receipts.tar.gz) · [Separate exact transfer](alpine_9117_customs_marker/transfer-receipts.tar.gz)

## Evidence and repeat

All native stages used source `4c4654980b149cb610eabd3a9b7200b6b0debf0e` and Godot `4.6.stable.official.89cea1439` at fixed 60 FPS. The engine SHA-256 is `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`. The fixture SHA-256 is `a7c6451c270638d907ff4a619baf740b78f0275b3ac83e68a46f10ae063a8a84`. The positive proof SHA-256 is `cee97a5978b177a107c2a0b6e4cbd4ed437249e0926be3f02a5066294c997bbe`. All scratch fixtures were removed and the private imports released after the runs.

Run the following from the repository root to verify and unpack all three archives. Each archive contains frozen inputs, exact command records and raw native evidence.

```bash
set -euo pipefail
bundles=docs/verification/alpine_9117_customs_marker
check() (
  archive=$(mktemp -d)
  printf '%s  %s\n' "$1" "$bundles/$2" | sha256sum -c -
  tar -xzf "$bundles/$2" -C "$archive"
  cd "$archive"
  sha256sum -c SHA256SUMS
  if test -f native.SHA256SUMS; then
    sha256sum -c native.SHA256SUMS
  fi
  if test -f freeze.SHA256SUMS; then
    sha256sum -c freeze.SHA256SUMS
  fi
)
check 334a913c1639bfe202d18d765963bd902d96306623d99fcc0759abf23102e0fb receipts.tar.gz
check 756cb369b4c39581d267d66551e5b63f6306a02f164dfacdc54fce775945663a route-receipts.tar.gz
check d20e83f619b738ddd7c813d8c7b9e851be7c54e400f828280bb0c905fb3da860 transfer-receipts.tar.gz
```

For a native repeat, build a fresh private import in `/dev/shm` from the exact source with `git archive` and the pinned engine’s headless `--import`. The runners check private path prefixes `customs9117-project.`, `customs9117-win-project.`, and `customs9117-transfer-project.` for the three archives, respectively. All accept `--repo`, `--box`, and `--godot`. For the strict and HUD checks, copy the fixture, archived `native/run-stability.py`, `native/run.py`, observer, and `wrong-shot.SHA256SUM` to a fresh evidence directory with the runner files under `native/`. Create `native/import-passed` after a successful import. Run `native/run-stability.py` with the positional stage `stability`, then `native/run.py` with `wrong`. Run `proof.py` or `transfer.py` from their respective extracted archives and set `--out` to an unused directory directly under that archive. The primary reuses sealed strict receipts, and the transfer verifies the sealed primary result and exact lite proof before launching. The corresponding command and terminal receipts preserve argv, solver controls, timeouts and fixture digests.
