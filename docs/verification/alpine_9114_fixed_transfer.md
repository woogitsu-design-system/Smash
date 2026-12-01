# Transferring the Quarter-turn Customs proof to the fixed table

The five aims that earned three stars on the 90° table removed four of the required five jars on the fixed table. All five aims fired. The fixed replay reproduced the earlier `[1, 1]` counts after its first two shots.

## Fixed five-aim comparison

The control uses the exact preregistered fixed fixture from the original Quarter-turn Customs study. Its decoded geometry matches the turned board. The fixed fixture omits `platform.turn_step_degrees: 90`. Both fixtures require five orange jars and grant eight rounds with 5/7-shot star limits. The full-scene stock replay used the complete turned proof at its exact binary32 coordinates. [Original fixed and turned observations](alpine_9114_quarter_turn_customs.md) · [Turned three-star proof](alpine_9114_quarter_turn_completion.md)

| Table | Cumulative counted jars | Result on the fixed aim sequence |
| --- | --- | --- |
| 90° per resolved shot · archived | `[1, 2, 3, 4, 5]` | Three stars |
| Fixed 0° · new | `[1, 1, 1, 3, 4]` | Below quota after five shots |

The fixed board counted nothing new on shots two and three, then added two jars and one jar. Its first two counts agree with the earlier fixed observer, which recorded READY after shot two. This comparison covers the same five aims on the same authored layout under the two turn settings. Other fixed-board routes and later contact identities remain unmeasured.

## Evidence and repeat

The source was `3e59135fe985b07cb18780bb51e80a33143b1529`, tree `e401616fb928e408be6363415a525c50b2ac4066`. The runner verified all 1,145 scoped Git blobs before and after the replay. It used full Alpine scenery, HUD off, fixed 60 FPS, ordinary energy and zero bonus rounds. Godot `4.6.stable.official.89cea1439` had binary SHA-256 `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`. The fixed fixture SHA-256 was `0086375fd69f68e35a8bd036fa0fc86d85c909e481c5852f8882270380abd5a1`. The unchanged proof SHA-256 was `54ec94dfbe3af93e9dd5820568d394f59aae9b51c67667553e0d139d4a9e4630`.

The import, runner and sole Godot replay recorded exit zero. The log retains a shutdown resource notice. The outer monitor reported status 1 when returning buffered output. The archive retains that transport note and the complete native receipt. The private fixture and temporary runtime data were removed. [Evidence archive](alpine_9114_fixed_transfer/receipts.tar.gz)

```bash
bundle=docs/verification/alpine_9114_fixed_transfer/receipts.tar.gz
printf '%s  %s\n' 0655992fe1e8da19629b2ed588409512314955e5737db460c9a2cce266948cb6 "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
repo=$PWD
(cd "$archive" && sha256sum -c SHA256SUMS && sha256sum -c native.SHA256SUMS)
python3 -B "$archive/verify_inputs.py" "$repo"
```

The offline verifier joins the fixtures, turned proof and reference logs to the merged #11 Git archives. To repeat the one stock stage, use `run.py` with `--repo`, `--box`, `--godot`, and a fresh `--out`. Use a private `/dev/shm` import at the pinned source and engine. The stock script reads the same exact five aim vectors and records each prefix.
