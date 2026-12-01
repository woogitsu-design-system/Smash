# Moving Signal Flare's burst grant from shot two to shot three

Signal Flare's three archived full-scene aims earned three stars with the burst grant on shot two. Moving the grant to shot three reduced removals from 11 to eight on the same aims. Both schedules removed five on the shared opening shot.

## Fixed comparison

Indexed campaign level 112 served as the reference. Both lab arms used unindexed ID 9212. Arm A was the decoded campaign fixture with only its ID changed. Arm B changed `ball_sequence` from `{"2":"burst"}` to `{"3":"burst"}`. Both arms retained the same 12 bodies and poses, quota of 11, 10 rounds and 5/7 star limits. Both lab recipes passed the stock authored layout checks. The archived `solution_112.json` supplied all three aim vectors at full precision. [Campaign evidence](../agents/gameplay.md#alpine-return-111115)

| Full-scene replay | Cumulative removals by shot | Result |
| --- | --- | --- |
| Indexed 112, burst on shot two | `[5, 9, 11]` | 3★ in three shots |
| Lab 9212 A, burst on shot two | `[5, 9, 11]` | 3★ in three shots |
| Lab 9212 B, burst on shot three | `[5, 7, 8]` | Below quota after three shots |

Each stock replay fired all three recorded aims. The indexed run and A matched at every depth and in their final verdict. B began after that parity check passed. After the opening, A added four and two counted removals, while B added two and one. The final count for B equals the eight removals documented for an earlier all-normal replay of these aims. That earlier result is historical context.

Aim two lies nearest `p04`, a soda can in the rear-left cargo group. Aim three lies nearest `p05`, the wooden base of the right-hand stack. The stock replay records cumulative removals and the win result for these three fixed aims. The separate passive observation below records contacts and counted item IDs.

## Evidence and repeat

The three stock runs used source `8d3bfc003ef07a0cbe3924cb8247521c7d3b4a35`, tree `e401c51c9765cb8fd5f578aafe5f9f1c4e32e545`, and Godot `4.6.stable.official.89cea1439`, binary SHA-256 `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`. The runner verified 904 runtime files against the pinned Git blobs. It launched separate stock processes at fixed 60 FPS with full Alpine scenery, HUD off, ordinary energy and zero bonus shots. Each process exited zero. The two lab logs contain shutdown resource notices after their replay results. The only installed scratch fixture was removed after each lab stage.

The archived proof SHA-256 is `e17a4aa8a3640bbf41c7721aa1e6a68c4b1c20e440262bbc03c344d3f575c302`. The A and B fixture SHA-256 values are `98dbc07eb80f66ef6aaa47e08adaa69862988e40ae63ed4cabc1dd0f70f5c55d` and `419ab5bd6d0d191b70944ca86394376359398ecc9474dc686bc21ab9d16e4d58`. The archive contains the frozen plan, authored recipes, exact fixtures and proof, runner, and unedited stock commands and logs. It preserves the observer script from preparation. [Evidence archive](alpine_112_burst_order/receipts.tar.gz)

```bash
bundle=docs/verification/alpine_112_burst_order/receipts.tar.gz
printf '%s  %s\n' df35c9624eb4ede20a2e318184a7a99fc5e942284db6c51923e2d507f221bb64 "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
(cd "$archive" && sha256sum -c SHA256SUMS && sha256sum -c native-stock.SHA256SUMS)
```

To repeat the pinned stock runs, set `repo` to a checkout containing the pinned revision, `box` to an existing private tmpfs import of that revision, and `godot` to the verified binary. Create a fresh `repeat=$(mktemp -d /dev/shm/signal-flare-repeat.XXXXXXXX)`, then run `python3 -B "$archive/run.py" --mode stock --repo "$repo" --box "$box" --godot "$godot" --out "$repeat/native"` with the matching toolchain active. The runner checks source and engine before starting the indexed reference.

## Separate passive observation

Two later full-scene replays used the same fixtures and uninterrupted aim queue. Their fired projectiles matched the authored grant schedules. The recorded per-shot counts and outcome agreed with stock in both arms. A ended in VICTORY with three stars. B returned to READY with seven rounds left.

| Shot | First reported collider in both arms | A variant · newly counted IDs | B variant · newly counted IDs |
| --- | --- | --- | --- |
| 1 | `p07` · juice carton | Normal · `p03,p07,p08,p09,p11` | Normal · `p03,p07,p08,p09,p11` |
| 2 | `p02` · apple can | Burst · `p01,p02,p04,p06` | Normal · `p02,p04` |
| 3 | `p05` · small wooden crate | Normal · `p05,p12` | Burst · `p05` |

Both openings reached READY with the same five counted left-side products. For the second aim, both deferred first-contact callbacks identified the front-left apple can `p02`. They reported the same world point 11 physics frames after launch. A had cleared all nine left-side products at the second READY boundary. B still had two left-side targets to clear after shot three, `p01` and `p06`. The third callback identified the right-stack crate in both arms, at world positions 6.48 mm apart. A counted two right-stack products and B counted one. The projectile callback reports contact index zero from the first integration sample containing contacts. Tracker callbacks identify the credited removals.

Both observer processes exited zero and the independent readback matched the sealed stock counts. The supplemental archive SHA-256 is `353ca5a1564d61e884ab3a3ff777ff20e3259031bed7498202471bc809bef701`. It includes the two raw traces, verification readouts and the original stock receipts. In the extracted supplemental archive, verify `observer-input.SHA256SUMS` and `native-contact.SHA256SUMS` alongside the primary manifests. `contact-only.py` validates the sealed stock evidence and the pinned import offline by default. With `--run` it executes only the two observer replays. [Supplemental evidence archive](alpine_112_burst_order/contact-receipts.tar.gz)
