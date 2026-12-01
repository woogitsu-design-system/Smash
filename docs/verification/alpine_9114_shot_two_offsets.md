# Two shot-two X offsets preserve the Quarter-turn Customs win

Both tested 20 mm offsets of shot two preserved the five-shot, three-star win on the 90° Alpine 9114 fixture. Each independent stock full-scene replay counted `[1,2,3,4,5]`, matching the archived zero-offset result. [Five-shot control and exact proof](alpine_9114_quarter_turn_completion.md)

| Full-scene arm, HUD off | Shot-two world X, binary32 in network byte order | Exact cumulative counts | Result |
| --- | --- | --- | --- |
| Archived control | `bedc28f6` | `[1,2,3,4,5]` | Three stars |
| −20 mm | `bee66667` | `[1,2,3,4,5]` | Three stars |
| +20 mm | `bed1eb85` | `[1,2,3,4,5]` | Three stars |

Each variant changes only shot two's world-space X coordinate. The requested offset is rounded once to binary32, giving actual shifts of about ±20.000011 mm. The other 14 coordinate words are identical to the archived proof. The exact fixture, quota of five, eight ordinary rounds and five-shot three-star limit are shared. Each replay fired all five aims and first reached quota on shot five.

The archived control was reused. The two measured arms used `363168943a6dd57b77c6522ed099ffb427f30f97`, tree `4c322770e742a124f338a1d5f39dd722dff0b59b`. All 1,145 scoped Git blobs and executable modes matched the earlier control at `3e59135fe985b07cb18780bb51e80a33143b1529`. The engine, fixture and stock replay driver matched the archived controls. Each measured arm ran Godot `4.6.stable.official.89cea1439` with Jolt at fixed 60 FPS in a separate process with fresh XDG paths. Both native processes exited zero and emitted ObjectDB and resource diagnostics after the result. The fixture and private imported project were removed.

The evidence covers the two sampled world-space aim points on one route. The stock driver records prefix counts and the three-star result. Contact identity, touch input and phone behavior remain unmeasured by this trial. [Separate two-shot contact observations](alpine_9114_quarter_turn_customs.md)

## Evidence and repeat

The bundle includes the unchanged fixture, archived control, exact variants, stock logs and portable native instructions. Verify and unpack from the repository root into a writable temporary directory. [Evidence archive](alpine_9114_shot_two_offsets/receipts.tar.gz)

```bash
set -euo pipefail
bundle=docs/verification/alpine_9114_shot_two_offsets/receipts.tar.gz
printf '%s  %s\n' 5f0d26b10edc7fee020299d13820d0d8b21a7e4b9be8a01feb2f9308a5d00dd1 "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
repo=$PWD
(cd "$archive" && sha256sum -c SHA256SUMS && sha256sum -c frozen.SHA256SUMS && python3 -B verify.py && python3 -B prepare.py "$repo")
```
