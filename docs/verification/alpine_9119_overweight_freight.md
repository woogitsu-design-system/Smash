# Overweight Freight clears the same route with an ordinary fourth shot

Overweight Freight 9119 won in four shots in the full scene. Replaying all four exact aims with the heavy grant removed produced the same removal counts and three-star win. The ordinary fourth shot supplied the last counted removal needed for that route.

A follow-up placed two targets on a low loaded pallet and checked its state before the planned fourth shot. [Freight Weigh Station](alpine_9119_freight_weigh_station.md) · [Forward Mobile opening capture](alpine_authored_opening_visual_review.md)

The authored board contains 14 bodies and requires ten of 11 counted products. It gives 11 rounds, a six-shot three-star limit and a heavy ball on absolute shot four. Both strict no-shot checks passed at 210 and 1,200 ticks. They measured 0.63 mm maximum displacement and 0.03° maximum tilt, with zero damage, zero removals and READY.

| Run | Search simulations | Independent exact replay | Fourth shot |
| --- | ---: | --- | --- |
| Authored lite, beam 3 and five aim samples | 210 | `[5,10]`, three stars | Victory after shot two |
| Authored full scene, beam 1 and center aims | 37 | `[3,7,9,10]`, three stars | Authored heavy grant |
| Full scene, same exact aims with grant removed | — | `[3,7,9,10]`, three stars | Normal ball under stock rules |

The control removed only the `ball_sequence` field. Both full-scene runs used the same proof bytes, SHA-256 `48d4afc2cf5a1263bc9ffbc2dfdc6ba24092fa17ee1b763f72451e40bbe3d192`. They reached nine removals after three shots and ten after four. The ordinary fourth shot was sufficient for the observed win.

The right tower is supported by two uncounted wooden crates, `p01` and `p03`. The first full-scene aim lay near the authored center of the upper crate `p03`. The fourth aim lay within 0.001 mm of the authored center of foreground apple can `p04`. The stock replay records counts. The actual impacts, which targets fell on each shot and the proposed late tower break remain unobserved.

The runs used source `4c4654980b149cb610eabd3a9b7200b6b0debf0e`, tree `8d7be0dcfc00d705b9373236026b755b0fba51e5`, and Linux Godot `4.6.stable.official.89cea1439` with Jolt at fixed 60 FPS. All six primary stages and the separate control replay exited zero. The primary lite search logged a Jolt job-limit warning, and relevant solve and replay logs retain resource diagnostics at shutdown. The private project was removed. The archive includes the exact fixtures, authored recipe, manual runner, full proof, native logs, control launch provenance and offline readback. [Evidence archive](alpine_9119_overweight_freight/receipts.tar.gz)

Verify the archive from the repository root. The extracted `REPRODUCE.md` records the native commands and fixed-proof checks.

```bash
bundle=docs/verification/alpine_9119_overweight_freight/receipts.tar.gz
printf '%s  %s\n' 357595006472bb584aeb9d33de2478e0b3a781bed737d01ea6bcf0e2306866dd "$bundle" | sha256sum -c -
out=$(mktemp -d)
tar -xzf "$bundle" -C "$out"
(cd "$out" && sha256sum -c SHA256SUMS && python3 -B readback.py)
```

[Freight Dividend](alpine_9119_freight_dividend.md) followed with a separate fixture and a stock Heavy purchased in each private game profile.
