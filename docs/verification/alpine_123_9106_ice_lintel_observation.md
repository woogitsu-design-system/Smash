# The Alpine 9106 lintel crossed its tilt threshold seven frames before the cap drop

The exact two stock-witness aims reproduced `[1, 6]` on seed 123/9106. Shot one returned READY at frame 127 with p01 as the sole credit. Shot two fired on that same physics callback and all six ice targets were credited by the victory readout at frame 491. The independent stock profile had already computed quota five and rejected F6 because its first quota crossing was on shot two.

| Shot | Exact big-endian float32 XYZ words | First reported contact | New tracker credits in event order |
| --- | --- | --- | --- |
| 1 | `3f199a8b3f846a79bee6683d` | p26, frame 41 | p01 (121) |
| 2 | `3e947e293f846a3cbee6678b` | p03, frame 138 | p04 (214), p03 (229), p02 (291), p25 (296), p05 (490) |

Every counted event marked destruction false. The shot-two projectile callbacks reported p03 and p04. The stock projectile reports a bounded set of contacts. The timing trace supports sampled ordering.

The observer measured subsequent poses against the live shot-one READY sample, without moving or restoring any body. The p03 and p04 floor pieces crossed their motion thresholds at frames 139 and 163. Lintel p05 reached 3.014° of inclination change at frame 183, with 10.02 mm of translation. Cap p25 first dropped at least 50 mm at frame 190, with a measured drop of 51.82 mm. Both were present at their first threshold samples. Floor piece p02 crossed its motion threshold at frame 233. The lintel threshold preceded the cap threshold by seven sampled frames. These positions and callbacks establish sampled ordering without identifying which contacts or support changes caused the drop.

The run used the exact fixture SHA-256 `2bd2a4b41913828718e5f14491f3931745eed0ea4b4db8dbb506e6c84fffd5a5` and source `fa4aa09d4d235b2117c5f95274aa715723d46b7e`. Both shots fired ordinary balls in one fresh lite world at fixed 60 FPS with the six-target, six-shot stock profile override. The one private import and one replay exited zero. The raw replay preserves 490 pose frames, all reported contacts and credits, and the engine’s shutdown resource diagnostics. Cleanup removed the observer and fixture overlays, released the private runtime and stage folders, and reverified all 1,179 pinned paths.

For offline verification, extract this evidence archive and run `sha256sum -c RECEIPT_SHA256SUMS` from its root. Extract `9106-observer-freeze.tar.gz` into a separate directory and run `sha256sum -c SHA256SUMS` there. From that directory run `python -B run.py readback --repo "$REPO" --receipts "$EVIDENCE"` with the pinned Git object available and `EVIDENCE` set to the absolute path of this archive’s `evidence` directory.

[Sealed two-shot timing trace](alpine_123_9106_ice_lintel_observation/receipts.tar.gz) · [Stock profile and exact witnesses](alpine_123_9106_ice_lintel_profile.md)

A later variant moved the scored cap to the deck and used these same two recorded aims. [Fixed contrast and separate stock search](alpine_123_9106_ground_cap.md)
