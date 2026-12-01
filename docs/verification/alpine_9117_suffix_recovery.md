# Recovering from the weak Customs Marker opener

The exact +20 mm X opener counted one jar. A new three-aim suffix reached the authored six-jar quota in four total shots. An independent stock full-scene replay verified three stars with cumulative removals `[1, 4, 5, 6]` and the protected bottle preserved. The earlier exact suffix on the same opener finished at `[1, 3, 3]`. [Earlier isolated aim comparison](alpine_9117_isolated_aim.md)

## Locked root and bounded search

The experiment kept the original 9117 fixture, quota, ten rounds and 5/8 star limits. It fixed the exact previously observed shifted first aim. The copied stock solver replayed it once and returned READY with nine rounds. Only `p03` counted. The tracker’s gone roster contained `p03` and uncounted `p08`. The protected bottle `p01` was still present and the protection latch was clear. This matches the relevant setup and count of the separate one-shot observation. [One-shot observation](alpine_9117_opener_contact.md)

From that root, the one full-scene search used beam width three and one center aim per eligible body, at the authored cap of five total shots. It found a provisional three-star route in **63 simulations** of the planned maximum 141. Stock protection rules remained active. The independent stock replay reconstructed the proof from the fresh scene, with HUD off, fixed 60 FPS and the base cannon. It fired every stored aim, first reached quota on shot four and earned three stars. Stock checks protected loss before awarding victory.

| Shot | Exact binary32 XYZ, network order | Cumulative counted jars |
| --- | --- | ---: |
| 1 · locked opener | `3ed1eb853f89374c3e0f5c29` | 1 |
| 2 | `bee5286d3f7998ebbed10b7c` | 4 |
| 3 | `bf3d1e213f86657bbf064a91` | 5 |
| 4 | `3f06afd23fc28acfbed59408` | 6 |

This is one verified recovery on the unchanged board. Shorter routes and first-contact identities for the new suffix remain unmeasured.

## Evidence and repeat

Native source was exact `3e59135fe985b07cb18780bb51e80a33143b1529`, tree `e401616fb928e408be6363415a525c50b2ac4066`. The runner verified all 1,145 scoped Git blobs before and after the two stages. The engine was `4.6.stable.official.89cea1439`, binary SHA-256 `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`. The fixture SHA-256 is `a7c6451c270638d907ff4a619baf740b78f0275b3ac83e68a46f10ae063a8a84`. The exact proof SHA-256 is `ddd1ad895aa5568175ef06e1736bf156b33f31bef3e87823a2f86277fd2610b1`.

Both native stages exited zero. The search log retains a Jolt job-limit warning, and both logs retain shutdown resource notices. The separate outer execution monitor returned status 1 when delivering buffered output. The archive retains that transport note alongside the import and launcher exit-zero receipts. The temporary fixture and solver scripts were removed, and the private import was released. [Evidence archive](alpine_9117_suffix_recovery/receipts.tar.gz)

```bash
bundle=docs/verification/alpine_9117_suffix_recovery/receipts.tar.gz
printf '%s  %s\n' 8264bad29122e09b25e9d038c5cf22e0a0421048be47f20a94adee1fb04213c3 "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
repo=$PWD
(cd "$archive" && sha256sum -c SHA256SUMS && sha256sum -c native.SHA256SUMS && python3 -B verify_inputs.py "$repo")
(cd "$archive" && python3 -B read_completion.py --search-log native/search/native.log --search-exit 0 \
  --proof native/completion.json --replay-log native/replay/native.log --replay-exit 0)
```

To repeat the two-stage search and verification, use `host_run.py` with `--repo`, `--box`, `--godot`, and a fresh `--out`. Use one private imported `/dev/shm` project at the pinned revision and engine. `solver.diff` documents the temporary copy’s locked-root changes. The host runner removes that copy and runs stock replay only after a complete provisional search win.
