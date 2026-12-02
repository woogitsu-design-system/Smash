# The seed 123 / 9106 ice gate reproduced its F6 rejection

The exact Alpine fixture passed both strict settling windows. At 210 and 1,200 ticks its maximum endpoint displacement was **5.90 mm** and its maximum tilt was **0.21°**, with zero removals or damage and the game READY. The stock lite profile reproduced `[1, 6]` in 292 charged simulations and matched both archived ordered survivor lists. [Original benchmark](alpine_123_124_fixed_shortlist.md)

The 34-piece fixture counts six ice targets. The profile uses a temporary goal of all six targets and six profile rounds. Stock calibration computes quota five from that profile, leaving one target of slack. One opening credit is within F5's limit of 3.25. The first count reaching five came on shot two, before the F6 window of shots four through six. The F6 rejection stands.

## Exact stock witnesses

The depth-one witness and the first aim of the depth-two witness have identical big-endian float32 XYZ words. The stock solver's in-process exact replays reported one and six credits, respectively. The survivor lists show p01 alone absent from the counted set at depth one, and p01–p05 and p25 absent at depth two.

| Shot in the depth-two witness | Big-endian float32 XYZ words |
| --- | --- |
| 1 | `3f199a8b3f846a79bee6683d` |
| 2 | `3e947e293f846a3cbee6678b` |

## Pending mechanics check

In the authored layout, ice cubes p01–p04 carry lintel p05, which supports the column capped by ice cube p25. The pending fixed trace would test whether the lintel moves before that cap drops on the second shot. This profile establishes the exact nested aiming sequence and credit result. It leaves the contact sequence, body movement timing and independent replay unmeasured.

## Evidence and offline readback

The run used the original fixture SHA-256 `2bd2a4b41913828718e5f14491f3931745eed0ea4b4db8dbb506e6c84fffd5a5`, source `fa4aa09d4d235b2117c5f95274aa715723d46b7e`, tree `dfd4f26e9bdae22b92e5a5bb6442474a4c7859a9`, and Godot `4.6.stable.official.89cea1439` at fixed 60 FPS. The profile used beam two, three aim offsets and witness capture. All four processes exited zero. The profile logged an ObjectDB warning and resource diagnostics at shutdown. The runner verified all 1,179 scoped stock files before and after the batch and released the fixture, private project and transient state.

The archive SHA-256 is `060a91c3876f2160019c8efa94c3c131fe30efc2ed5b6dae24b729e25d10b5c2`. The terminal SHA-256 is `605108631db848f58264fb8359e2614ddee81ab30bf0e9329cc17c5530dd5b4c`. The archive contains the sealed inputs, raw process receipts and native logs, terminal, and CPU-only readback. The extracted readback verifies stage controls and log digests, reconstructs the exact witness words, and compares the gate calculation and cleanup receipt. [Profile evidence archive](alpine_123_9106_ice_lintel_profile/receipts.tar.gz)

Run from the repository root. Set `TMPDIR` to a writable directory with space for the extraction.

```sh
archive=docs/verification/alpine_123_9106_ice_lintel_profile/receipts.tar.gz
printf '%s  %s\n' 060a91c3876f2160019c8efa94c3c131fe30efc2ed5b6dae24b729e25d10b5c2 "$archive" | sha256sum -c -
out=$(mktemp -d)
tar -xzf "$archive" -C "$out"
cd "$out/alpine-123-9106-profile"
sha256sum -c CONTENTS.sha256
python3 -B readback.py | cmp readback.json -
```
