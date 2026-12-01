# First-shot checks on two rejected Alpine layouts

A finite sweep of fresh one-shot worlds found the same maximum removal count as the historical stock profile on each of two F5 rejects. The tagged gate on 127/9103 had a unique 11-removal aim among 87 generated aims. The percentage-goal masts on 123/9105 had a unique six-removal aim among 66. Both opening counts exceed their respective historical F5 limits.

## Stock reference and fresh sweep

The two fixtures preserve different authored challenges. On 127/9103, three ice cubes carry a shared lintel and its tagged cargo. The two foreground jam targets occupy separate supports. On 123/9105 the layout uses independently supported masts and a percentage goal with targets toward the front. Both historical runs stopped at F5. [Tagged gate selection](alpine_125_127_gate_shortlist.md) · [Percentage masts benchmark](alpine_123_124_fixed_shortlist.md)

| Fixture | Historical bounded lite profile | F5 opening / quota | F5 ceiling | Generated fresh aims | Maximum / ties |
| --- | --- | ---: | ---: | ---: | ---: |
| 127 / 9103 | `[11,12,13]`, 192 simulations | 11 / 12 | 7.8 | 87 | 11 / 1 |
| 123 / 9105 | `[6,8,9,10]`, 308 simulations | 6 / 9 | 5.85 | 66 | 6 / 1 |

Both sweeps ran unchanged `probe_first_shot.gd` once on the exact archived raw fixture, with six profile rounds and a high goal override that resolves to the effective target supply (13 and 10 respectively). The historical F5 quota was computed after profiling. The probe generated points from a no-shot stock snapshot and ran each aim from its own fresh lite world, in batches of at most 40. It verified one actual shot and READY or terminal and read each count after its whole batch finished. No extra aims were supplied. The recorded maximum is over this finite list. The probe reports the first maximum in generation order and the number of ties. It does not expose a ranked shortlist or the full per-aim record.

The snapshot supplies starting aim geometry for the sweep. The stock profile also predicts outcomes from restored snapshots, ranks them and chooses a bounded exact shortlist. The two methods agree on each opening count here. Historical profile output provides no exact winning first-depth aim, so matching counts cannot establish historical aim or rank parity. [Earlier first-depth trace](alpine_113_9106_first_depth.md) · [Earlier check of batch-return timing](alpine_113_9106_opening_dwell.md)

| Fresh sweep maximizer | XYZ binary32, network byte order | One-aim proof SHA-256 |
| --- | --- | --- |
| 127 / 9103 | `3df5d0543f7febbfbdccc208` | `45c6c74b7da210e3c25e85e966ff1fc3bbb2acd76eb17ccaf227a246fb3e50b4` |
| 123 / 9105 | `b81873893f8e14463d240744` | `e62afec0c19b33d22d3f49392b344e2821dcc2e0e396a82bc2c360008370c79c` |

## Separate solo contact traces

One fresh lite replay per board fired the exact sweep maximizer with six profile rounds and the same effective goals of 13 and 10. Both returned to READY. The observer listened for the first reported projectile contact and tracker credits in the stock level simulation. Its counts matched each fresh sweep maximum.

| Fixture | First reported collider | Physics frames from launch to callback | Counted / gone at READY |
| --- | --- | ---: | ---: |
| 127 / 9103 | `p21`, foreground jam jar | 10 | 11 / 20 |
| 123 / 9105 | `p10`, foreground small wooden crate | 9 | 6 / 6 |

Both reported colliders are foreground counted targets and stayed outside the gone and counted-removal masks. On 127/9103 the replay credited all 11 tagged products in the stacks, distributed **4 / 4 / 3** across the authored columns from left to right. Both foreground jars remained. The other nine gone bodies were outside the credited set. Only `p17` carried `destroyed=true` in its counted-removal callback. On 123/9105 the six credited and gone IDs were `p01`, `p05`, `p06`, `p07`, `p08` and `p09`, **two from each front mast**. All six counted-removal callbacks carried `destroyed=false`. These distributions join the tracker IDs to the authored fixture positions.

The recorded collider comes from the deferred first-contact callback. It identifies the reported body and the callback's frame. It does not show the full collision order or establish which contacts led to removals. The single fresh world also differs from the original profile's restored-snapshot ranking step. [Prior callback observer](alpine_9102_opener_contact.md) · [Prior solo replay](alpine_113_9106_solo_opening.md)

The 123 native replay exited zero and emitted a complete trace. Its original host readback marked the stage incomplete after looking for `event` where the trace uses `kind`. A separate offline readback validated the same raw trace with the correct field. Both receipts are preserved, and no second native replay was run.

## Reproduction

The sweeps and solo replays used source `437bb94154dd1b8b3c3ca8b369dd7a220776d122`, tree `ef706f67a57364210f9726d0d47d51226df4b738`, and Godot `4.6.stable.official.89cea1439` with Jolt at fixed 60 FPS. The engine binary SHA-256 is `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`. All native runs exited zero. The 123 sweep log records a Jolt job-limit warning. These measurements cover the two exact lab fixtures, one bounded sweep and one selected solo aim apiece. Later generator gates, other shot paths, full-scene play and device behavior were outside the experiment.

The archive retains each fixture, both stock references, the exact sweep and solo inputs and native logs, and the original host and corrected offline readbacks for 123/9105. From the repository root, verify and unpack it into a writable temporary directory. [Evidence archive](alpine_123_127_f5_openings/receipts.tar.gz)

```bash
set -euo pipefail
bundle=docs/verification/alpine_123_127_f5_openings/receipts.tar.gz
printf '%s  %s\n' 6c973582bf3c590928dc800756cb224a0b95a011a8787e974310120bc0a00782 "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
(cd "$archive" && sha256sum -c SHA256SUMS)
```

For fresh reproduction, prepare a private imported project at the pinned revision without lab or campaign shadows for the selected ID. Install `$archive/$case/fixture.json` at `tests/gameplay/levels/level_$id.json` in that project. Use a clean environment with independent XDG directories per process. Set `case` to `127-9103` or `123-9105` and `id` to its level number. In the solo command, `proof` is the archive's `$case/solo/proof.json`. Compute `fixture_sha` and `proof_sha` from those exact files, and use an unused absolute `new_trace` path.

```bash
"$godot" --headless --path "$box" --fixed-fps 60 \
  -s res://tools/gameplay/probe_first_shot.gd -- "$id" 6
"$godot" --headless --path "$box" --fixed-fps 60 \
  -s "$archive/trace-v2.gd" -- "$id" "$fixture_sha" "$proof" "$proof_sha" "$new_trace"
```
