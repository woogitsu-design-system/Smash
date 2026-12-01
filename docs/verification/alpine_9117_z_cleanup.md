# One cleanup shot after the isolated +Z route on Customs Marker

The exact isolated +20 mm Z route counted `[3, 4, 5]` on its first three shots. One appended aim reached the six-jar quota. A separate stock full-scene replay verified three stars with `[3, 4, 5, 6]` and the protected bottle preserved. [Archived isolated aim comparison](alpine_9117_isolated_aim.md)

## Verified root and cleanup

The earlier stock `won:false` result established that the original three aims finished below quota. For this follow-up, the copied stock solver replayed all three aims exactly and checked the live state before searching. The board reached READY with five credited jars, seven rounds available, `p01` still present and the protection latch clear. The credited IDs were `p02`, `p03`, `p04`, `p09` and `p11`.

The single bounded full-scene search used beam width three, one center aim per eligible body and the authored cap of five total shots. It found a provisional four-shot win in **six simulations** of the maximum 43. The independent stock replay used the exact proof in fresh full scenes. It fired all four prescribed aims, first reached quota on the appended shot and verified three stars. Stock checks protected loss before awarding victory.

| Shot | Exact binary32 XYZ, network order | Cumulative counted jars |
| --- | --- | ---: |
| 1 · locked | `3ec7ae143f89374c3e0f5c29` | 3 |
| 2 · locked +20 mm Z | `bf1031cc3f86644dbf07eecd` | 4 |
| 3 · locked | `bf2133793f999952bf1045ef` | 5 |
| 4 · appended | `3f55cd633f77f1993d798218` | 6 |

The result verifies one cleanup choice after the locked three-shot sequence. First-contact identity and the effect of other cleanup aims remain unmeasured.

## Evidence and repeat

The frozen fixture was `a7c6451c270638d907ff4a619baf740b78f0275b3ac83e68a46f10ae063a8a84`, with quota six, ten rounds, 5/8 star limits and protected `p01`. Source was `3e59135fe985b07cb18780bb51e80a33143b1529`, tree `e401616fb928e408be6363415a525c50b2ac4066`. The runner verified all 1,145 scoped Git blobs before and after the stages. The engine was `4.6.stable.official.89cea1439`, binary SHA-256 `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`. Both stages ran with full Alpine scenery, HUD off and fixed 60 FPS, and exited zero. The logs retain standard shutdown resource notices. The private fixture, overlays and project were removed. [Evidence archive](alpine_9117_z_cleanup/receipts.tar.gz)

The exact proof SHA-256 is `9ac41b01706c12f32ca88d2a8dff679eec8cf9cd5876f3cabd278b91cf0ae29c`. The terminal SHA-256 is `675158542284d9a9e49849214eb7ee3e99c0b7d34b8a622f9535acc65ec32c16`.

```bash
bundle=docs/verification/alpine_9117_z_cleanup/receipts.tar.gz
printf '%s  %s\n' 01422b523b165ab227c78122f4b76582486dc10fa3abbc8ce2fc32863b8db3a7 "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
repo=$PWD
(cd "$archive" && sha256sum -c SHA256SUMS && sha256sum -c native.SHA256SUMS && python3 -B verify_inputs.py "$repo")
(cd "$archive" && python3 -B read_completion.py --search-log native/search/native.log --search-exit 0 \
  --proof native/completion.json --replay-log native/replay/native.log --replay-exit 0)
```

To repeat both stages, use `host_run.py` with `--repo`, `--box`, `--godot`, and a fresh `--out`. Use a private imported `/dev/shm` project at the pinned revision and engine. `solver.diff` records the temporary copy's root-state checks. The host starts stock replay only after a complete provisional win.
