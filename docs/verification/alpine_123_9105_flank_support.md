# Seed 123 / 9105 left-flank support contrast

Both fixed lite openings removed the carton and ice pair on the left flank. The direct carton shot also removed a piece from the left mast, so the group failed the isolation criterion. The independent stock profile reached its computed quota of nine on shot two and failed F6. [Native receipts](alpine_123_9105_flank_support/receipts.tar.gz)

The single placement change translates fixture C’s grounded p06/p09 group in X/Z from (−0.25, +0.77) to (−0.80, +0.50) m. D preserves Y, all other placements, support links, ten counted pieces, authored 8/10 goal and 12 rounds. Its SHA-256 is 47c31cf9cc56cfd52ca1cc46a37a12447863b8d2412a3257526486d0bdb482ac. Source ec56f6908f27e8db91ddd49a9ce0fc4738c66b66 and Godot 4.6.stable.official.89cea1439, Jolt, fixed 60 FPS. Stock strict stability passed at 210 and 1,200 ticks with 1.76 mm maximum displacement, 0.05° maximum tilt, zero removals and damage, and READY.

## Two fixed fresh openings

| Aim | Exact little-endian XYZ | First reported product | Settled credited IDs by authored support group |
| --- | --- | --- | --- |
| Archived crate | 62d0c43d8094893f25932bbf | p10 crate | p01: p01; p03: p03; p06: p06, p09 |
| Left carton | 1f856bbfcdcc8c3f0ad7233f | p06 carton | p01: p07; p06: p06, p09 |

Each replay fired one normal projectile and returned READY under the stock lite profile controls, ten counted to finish and six rounds. The crate arm recorded p09 and p06 removal at physics frames 194 and 200. The direct carton arm recorded p06, p09 and p07 at frames 78, 127 and 137. Credit groups come from the exact roster and authored support links. The first-contact callback and settled credits leave intervening collisions unobserved. The static sweep correctly predicted the first reported products and could not establish survival or isolated removal.

## Independent stock profile

The one beam-two, three-offset, six-shot profile with witness capture recorded [4,9,10] in 234 simulations. The four-removal opening passed F5 against quota nine. The first crossing on shot two failed the four-to-six-shot F6 window. The previous paired position C reached quota on shot three with [5,7,9,10]. Its separate fixed three-shot replay was `[5,7,7]`. [Previous paired relocation](alpine_123_9105_paired_support.md)

D's stock witness for depth one uses the exact archived crate aim. The depth-two witness appends 8658a0bd8230733fae41013f. The depth-three witness appends 0036073fa0de7a3f47844abe to that same prefix. The profile's internal exact witnesses were preserved. A separate exact two-aim replay reproduced `[4,9]` and showed five credits across two authored groups on shot two. [Fixed depth-two replay](alpine_123_9105_flank_depth_two.md)

The left-carton observation and profile logged a Jolt job-limit warning. Both observations completed and the engine reported resource diagnostics on observation shutdown. All five native stages exited zero. The runner removed fixture and observer overlays, rechecked all 1,147 source blobs, and the launcher removed the private project and import. The scratch archive preserves original logs, both traces, terminal metadata, the exact input freeze and the independent helper readback.

From the extracted archive, run `sha256sum -c RECEIPT_SHA256SUMS`. Extract the inner `freeze-receipts.tar.gz` and run its `run.py readback --repo REPO --out NATIVE_RECEIPTS` against the outer archive’s `native/` directory. Compare the output to `native-readback.json`. Archive SHA-256 is `150e06bc8b25c0dee61a6c41b39b2358602d8569c3b5e02121546c6a3c374ce6`. [Receipt archive](alpine_123_9105_flank_support/receipts.tar.gz)
