# A tagged bridge as an Alpine ammo-transfer candidate

The fixed queue selected 127/9103, a tagged-cargo gate with a shared ice beam. Both strict stability checks passed. The stock lite removal profile opened with 11 counted removals against a computed quota of 12, exceeding the F5 limit of 7.8. This stopped the planned ammo comparison before an alternate schedule or any random play.

## Fixed selection

Before native use, the study fixed spread seeds 125, 126 and 127 in ascending order, always slot 9103. It selected the first `gate` or `deck` with at least one product resting on multiple authored supports. The slot has target depth five, 12 base rounds and six- and nine-shot limits for three and two stars. This contrasts with the percentage-goal masts used in the earlier nine-round study. [Earlier measured comparison](alpine_123_124_fixed_shortlist.md)

| Seed | Rebuilt base | Multiply supported item | Static decision |
| --- | --- | --- | --- |
| 125 | Pyramid | None | Outside the criterion |
| 126 | Pyramid | None | Outside the criterion |
| 127 | Gate | `p04`, supported by `p01`, `p02`, `p03` | Selected |

On 127, three ice cubes carry the ice beam and its three cargo stacks. The goal counts 13 tagged products among 29 bodies, including 11 in the stacks and two foreground jam jars. The beam and rear freight are outside the counted set. The layout therefore combines a shared foundation with separate foreground targets. This describes the authored challenge. The stock opening log does not identify a collision sequence.

## Native eligibility

The selected raw SHA-256 was `b1163f7a0efcb93c9e6b105a16754bb993a5e635ada8df3142aa597eac00cdfc`. The stock run regenerated the chapter, matching all 22 frozen chapter inputs. The 210- and 1,200-tick strict checks each reported **5.28 mm** maximum endpoint displacement, READY, zero removals and zero damage. The bounded lite profile was `[11,12,13]` in 192 charged simulations. The computed F5 quota was 12, using the final available count at depth three and preserving one target of slack. Both foreground jam jars appear in the opening profile's remaining roster. The measured opening of 11 exceeds `0.65 × 12 = 7.8`, so F5 rejected the board before calibration was written. The profile log includes a Jolt job-limit warning and shutdown resource notices. The targeted benchmark completed with a measured rejection.

The static queue contained three rows and produced one native case. That case was ineligible for a matched twelve- versus nine-round test. F6–F8, full-scene replays and F9 were unreached. The frozen procedure allowed those follow-ups only after the selected board cleared the prerequisite gates. It allowed no replacement seed. The result records an opening rejection on one tagged bridge and leaves ammo effects on that geometry unmeasured.

## Evidence and repeat

The static plan SHA-256 is `6d70d5beaac8c2a8fb37682e44e09a3f11e08d576adb5dad332e0c08a6afefc4`. The sealed `selection/selection.json` has SHA-256 `7ff8d32fd0a6697a7c42dcdc82c2f7ce65b49df317b7b6994a7df36948bf4b99`. The native terminal SHA-256 is `70beee1fa75d473651ce78aedc1564d349e829f99653242eb45f23b7403f3354`. The exact stock records are `native/output/9103/{settle,settle20,profile}.log` and `native/output/9103/result.json`. The archive contains the static selection, exact stage evidence and a checksum manifest of its contents. The native freeze and CLI log use portable paths. The original 38-row manifest in `provenance/` identifies the complete source run. [Evidence archive](alpine_125_127_gate_shortlist/receipts.tar.gz)

```bash
set -euo pipefail
bundle=docs/verification/alpine_125_127_gate_shortlist/receipts.tar.gz
printf '%s  %s\n' 93576dc31b979ce2cd9b077380908acbd78eef4086caf31fee7f004db1587a99 "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
(cd "$archive" && sha256sum -c SHA256SUMS)
```

Static generation used `11bd417bae922655ac5437a642bca5f877f47de1` with the cap option omitted. The native run used `85c2ba85f87da098f4fa4f459ecc8130a3be0f3f` and Godot `4.6.stable.official.89cea1439` with Jolt at fixed 60 FPS. The engine binary SHA-256 is `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`. The private launcher redirected the import path and cache and checked generation output against the frozen hashes. To repeat the stock case with the standard sandbox location, use the pinned native revision, Godot and a fresh output directory from the repository root.

```sh
python3 -B tools/gameplay/gen/alpine_lab.py --seed 127 --grammar spread \
  --benchmark --level 9103 --sandbox "$sandbox" --stage-timeout 600 --out "$out"
```
