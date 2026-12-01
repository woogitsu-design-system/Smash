# First reported contact on two Customs Marker openers

The exact opener and its +20 mm X counterpart both first reported contact with `p03`, the front-right orange jar. The reported points were 15.61 mm apart. Both shots counted `p03` on the contact callback’s physics frame. Only the exact opener also counted `p04` and `p11` before READY.

## One-shot comparison

Use the unchanged authored 9117 fixture, with six required jars, ten rounds and protected `p01`. The two fresh full Alpine worlds ran the stock `LevelSim` queue with HUD off, fixed 60 FPS and a normal projectile. Each world fired one prescribed aim. The shifted aim changed only X. The observer listened to stock launch, contact and tracker signals, then read the settled tracker mask. The two counts matched the first recorded prefixes of the archived three-shot control and the corresponding isolated +X arm. [Archived isolate](alpine_9117_isolated_aim.md)

| One-shot arm | Exact binary32 XYZ, network order | First reported collider | Counted IDs at READY |
| --- | --- | --- | --- |
| Archived opener | `3ec7ae143f89374c3e0f5c29` | `p03` · `jam_orange` | `p03`, `p04`, `p11` |
| +20 mm X | `3ed1eb853f89374c3e0f5c29` | `p03` · `jam_orange` | `p03` |

Both projectiles launched at physics frame 23 and reported `p03` on frame 33. At the callback the sampled `p03` center matched between arms. The reported points were `(0.422734, 1.038528, 0.664499)` m and `(0.431715, 1.037708, 0.677247)` m. In horizontal projection they were about 5.11° apart around the sampled jar center. The pre-run static sweep predicted `p03` as the first overlap for both aim paths. The two native callbacks identified that jar.

The tracker reported `p03` with `destroyed=true` at frame 33 in both arms. The exact arm later credited `p04` at frame 84 with `destroyed=false` and `p11` at frame 136 with `destroyed=true`. Both arms finished READY with nine rounds and protection intact. These one-shot observations reproduce the earlier three-versus-one prefix difference with the same reported opening collider. The first-contact callback reports contact index zero of the first integration sample containing contacts. The tracker events establish the credited removals and their frames. Downstream contact order remains unmeasured.

## Evidence and repeat

The fixture SHA-256 is `a7c6451c270638d907ff4a619baf740b78f0275b3ac83e68a46f10ae063a8a84`. The source was `3e59135fe985b07cb18780bb51e80a33143b1529`, tree `e401616fb928e408be6363415a525c50b2ac4066`. All 1,145 scoped Git blobs verified before and after the arms. The engine was `4.6.stable.official.89cea1439`, binary SHA-256 `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`. Both native processes exited zero and emitted complete traces. The separate outer execution monitor returned status 1 when delivering buffered output. The archive retains that transport note alongside the import and launcher exit-zero receipts. The temporary fixture and observer were removed and the private import released. [Evidence archive](alpine_9117_opener_contact/receipts.tar.gz)

```bash
bundle=docs/verification/alpine_9117_opener_contact/receipts.tar.gz
printf '%s  %s\n' b33d65d829a6c64f2e59730648fa0deebab044c3630250880dc822f846ddce2b "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
repo=$PWD
(cd "$archive" && sha256sum -c SHA256SUMS && sha256sum -c launcher.SHA256SUMS && sha256sum -c native.SHA256SUMS)
python3 -B "$archive/freeze.py" --repo "$repo" --verify
python3 -B "$archive/readback.py" exact "$archive/native/exact/trace.json"
python3 -B "$archive/readback.py" shot1-x-plus-20mm "$archive/native/shot1-x-plus-20mm/trace.json"
```

To repeat the two native readings, use `run.py` with `--repo`, `--box`, `--godot`, and a fresh `--out`. Use a private imported `/dev/shm` project at the pinned revision and engine. The imported project loads the same untouched LevelSim. The observer installs only in that scope and receives one exact aim per arm.
