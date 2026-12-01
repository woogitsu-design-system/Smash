# Five-shot completion of the Quarter-turn Customs opening

On the exact 90° Alpine 9114 fixture, one bounded search preserved both aims from the witnessed reveal and added three. An independent stock full-scene replay counted `[1,2,3,4,5]` and earned three stars by reaching the authored quota of five at the five-shot limit. The board has six counted orange jars, eight ordinary rounds and a seven-shot two-star limit. [Prior two-shot reveal](alpine_9114_quarter_turn_customs.md)

Both tested 20 mm shifts of the second aim also earned three stars on this route. [Second-aim offset comparison](alpine_9114_shot_two_offsets.md)

The same five aims on the fixed table reached four of the five required jars. [Fixed-table transfer](alpine_9114_fixed_transfer.md)

## Locked opening and exact proof

The search first fired the two locked aims in a fresh full scene with the HUD off. That root reached READY with `p01` and `p03` alone in both the counted and gone masks, two completed turns and six rounds left. A scratch derivative of the pinned stock solver seeded its beam with that result and searched depths three through five. It used width three, center aims, zero jitter and a 58-simulation ceiling. Snapshot simulations ranked candidate aims. The search replayed each retained continuation from a fresh start with the locked opening. It found the provisional win in **41 simulations**, including the exact root.

| Shot | Exact XYZ binary32 in network byte order | Stock replay count |
| --- | --- | ---: |
| 1 · locked | `3f19999a3f7851ec3f11eb85` | 1 |
| 2 · locked | `bedc28f63f7851ec3f333333` | 2 |
| 3 | `3ed709b93fb1eb80be0520a0` | 3 |
| 4 | `bf2666663f7851eb3dccccda` | 4 |
| 5 | `3eeb02b03f7ffd2fbf2a039b` | 5 |

A separate stock `replay_progress.gd` process verified every prefix. The first two aim words matched the prior reveal. The goal was first reached on shot five. The proof SHA-256 is `54ec94dfbe3af93e9dd5820568d394f59aae9b51c67667553e0d139d4a9e4630`. This establishes one complete route. The stock replay records counts and the three-star result. The angle and contact measurements come from the earlier two-shot trial.

## Evidence and repeat

Search and replay used source `3e59135fe985b07cb18780bb51e80a33143b1529`, tree `e401616fb928e408be6363415a525c50b2ac4066`, and Godot `4.6.stable.official.89cea1439` with Jolt at fixed 60 FPS. Both processes exited zero. The search log contains ObjectDB and resource diagnostics after the result. Preflight and postflight verified all 1,145 scoped source blobs. The fixture, temporary solver overlays and imported private project were removed.

The archive includes the exact fixture and aims, minimal solver diff and deterministic derivation, native logs, five-aim proof, offline readback and portable run instructions. Verify and unpack from the repository root into a writable temporary directory. [Evidence archive](alpine_9114_quarter_turn_completion/receipts.tar.gz)

```bash
set -euo pipefail
bundle=docs/verification/alpine_9114_quarter_turn_completion/receipts.tar.gz
printf '%s  %s\n' fb3f104cbd64ca1ee090e34694053a10a3d19243e7f94b8844df61ac0a50821e "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
(cd "$archive" && sha256sum -c SHA256SUMS && sha256sum -c frozen.SHA256SUMS && python3 -B verify.py)
```
