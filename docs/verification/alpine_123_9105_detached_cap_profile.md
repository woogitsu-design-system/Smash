# The seed 123 / 9105 detached-cap fixture reached quota on shot three

Exact fixture F reached stock search maxima of [5, 8, 9, 10] in 203 simulations. At computed quota nine, five removals on the opening shot passed F5. The first quota crossing on shot three failed F6. The earlier fixed-aim comparator measured [5, 9] on E and [5, 8] on F under the same E witness aims, with p08 surviving the fixed F course.

The stock depth-three witness fired three normal shots with the following little-endian float32 XYZ words.

| Shot | Exact words |
| --- | --- |
| 1 | `02ad1ebf11c7cc3fe67f2bbf` |
| 2 | `6d3d60bc9999893fa5a12fbf` |
| 3 | `b9bd1e3f0bfe7f3f7e3b2bbf` |

The stock depth-two witness shares the fixed comparator's opening aim and uses a different second aim. Its left-on-table list contains p08 and p10 from the counting roster. The depth-three list contains p10 as its sole counted survivor. The native stock profile supplied these in-process witnesses. There was no separate witness replay or product-contact measurement in this phase.

The sole run used Godot 4.6.stable.official.89cea1439 at 60 FPS, beam two, three offsets, a six-shot horizon and witness capture. The fixture SHA-256 was `229df6d8c8ce1bdc530b2217f9063071950dddbcf873c13a14816d0bb6873b0a` at source `a91689550c82dc328067a5d3e74663abe9dabf15`. Both strict windows had already passed on that exact fixture, engine and source, and their prior raw logs are included in the freeze. This phase ran one isolated import and one profile. Both exited zero. The raw profile log records a Jolt job-limit warning, an ObjectDB leak warning and two resources still in use at exit. The sealed readback accepted the result. The launcher removed the private fixture, project and transient stage directories, verified all 1,148 pinned source blobs again, and preserved the native log and terminal hashes.

To verify offline, extract this evidence archive and run `sha256sum -c RECEIPT_SHA256SUMS` from its root. Extract `F-profile-freeze.tar.gz` into a separate directory, run `sha256sum -c SHA256SUMS` from that directory, and run `python -B profile_only.py readback --repo "$REPO" --out "$EVIDENCE/native"` with the pinned Git object available and `EVIDENCE` set to the absolute path of this archive's `evidence` directory.

[Sealed profile and prior fixed-replay receipts](alpine_123_9105_detached_cap_profile/receipts.tar.gz)

A subsequent three-shot fixed replay reproduced the F witness, with `[5, 8, 9]` on F and `[5, 8, 8]` on G after moving p08 inboard. [Exact F/G comparison](alpine_123_9105_inboard_cap.md)
