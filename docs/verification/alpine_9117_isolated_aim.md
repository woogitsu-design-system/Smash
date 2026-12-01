# Two isolated aim changes on Customs Marker

Changing just the first aim by +20 mm X or just the second by +20 mm Z was enough to lose the archived three-shot win. Both full-scene replays fired all three aims and finished below the six-jar quota.

Separate observations identified the first reported jar for the shifted opener. A different three-aim suffix then earned three stars in four total shots from that same opener. [Opening contacts](alpine_9117_opener_contact.md) · [Four-shot recovery](alpine_9117_suffix_recovery.md)

The shifted second-aim route also recovered by appending one cleanup shot after reaching five jars in three. [Fourth-shot cleanup](alpine_9117_z_cleanup.md)

## Fixed comparison

The archived unshifted control earned three stars with `[3, 5, 6]`. An earlier test shifted every aim by the same world-axis vector. Its +X arm first differed from the control after shot one, and its +Z arm first differed after shot two. This follow-up applied each of those two coordinate changes in isolation. Each edited coordinate used the exact binary32 value from its corresponding all-shots arm. The other eight coordinate words matched the sealed control. The fixture, quota, ammunition, star limits and protected `p01` stayed fixed. [Earlier offsets and control](alpine_9117_aim_offsets.md)

| Offset | Archived all-shots counts | New isolated counts | First differing prefix from control |
| --- | --- | --- | --- |
| +20 mm X on shot one only | `[1, 2, 3]` | `[1, 3, 3]` | Shot one |
| +20 mm Z on shot two only | `[3, 4, 5]` | `[3, 4, 5]` | Shot two |

The X isolate gained two jars on the second shot and zero on the third. The all-shots X arm gained one on each. Both finished at three jars. The Z isolate reproduced the all-shots Z removal counts while keeping the first and third aims exact. Each edit is sufficient for a miss on this fixed route. The stock counts leave collision identities and the contribution of the other shifts unmeasured. This measures a headless fixed world-coordinate replay. Touch input and physical-device behavior remain unmeasured.

## Evidence and repeat

The two runs used the stock HUD-off full-scene prefix runner at fixed 60 FPS. Both native processes exited zero. The sealed control was reused after verifying the same source, engine, fixture, proof and replay-script pins. The source was `3e59135fe985b07cb18780bb51e80a33143b1529`, tree `e401616fb928e408be6363415a525c50b2ac4066`. The runner verified all 1,145 scoped Git blobs before and after the arms. The Godot engine SHA-256 is `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`. The fixture SHA-256 is `a7c6451c270638d907ff4a619baf740b78f0275b3ac83e68a46f10ae063a8a84`. The outer execution monitor reported status 1 after handing back the scratch path. The launcher receipt records exit zero and both raw replay records match the complete terminal ledger. The private import was released after checking fixture cleanup. [Evidence archive](alpine_9117_isolated_aim/receipts.tar.gz)

```bash
bundle=docs/verification/alpine_9117_isolated_aim/receipts.tar.gz
printf '%s  %s\n' 65337872074eee12f892b63ee75d710b6db441af77e1ad611b5fe61aa2539e8a "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
repo=$PWD
(cd "$archive" && sha256sum -c SHA256SUMS && sha256sum -c launcher.SHA256SUMS && sha256sum -c native.SHA256SUMS)
python3 -B "$archive/freeze.py" --repo "$repo" --verify
```

To repeat the two native arms, use `replay.py` with `--repo`, `--box`, `--godot`, and a fresh `--out`. Use a private imported `/dev/shm` project at the pinned revision and the pinned Godot build `4.6.stable.official.89cea1439`. The runner uses the sealed control and starts only the two isolated stock replays.
