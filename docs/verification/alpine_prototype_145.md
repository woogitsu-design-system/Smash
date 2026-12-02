## Private slot 145 · Stepped table

The private fixture reused the measured 104/9113 B layout in the stock Alpine scene, with only its top-level ID changed to 145. **Alpine lab 14** retained 32 products, a 94% removal goal requiring 16 of 17 eligible targets, 12 Normal rounds, 6/9 shot caps for 3★/2★, and 45° table steps. It loaded through the `data/levels/level_145.json` fallback outside the unchanged 140-level campaign index. [Sealed inputs, native Full logs and readback](alpine_prototypes_141_145/level_145-full-receipts.tar.gz)

One stock import, strict 210, strict 1,200 and the fixed-60 Full observer each exited 0 on Linux Godot 4.6 build `89cea1439` at source `4ad75d0b82f9197d4c43ae4a8cd89bcc3231d7a6`. Both strict checks retained all 32 products at READY, with zero removal and damage, 4.54 mm maximum displacement and 0.14° maximum tilt.

| Normal shot | Launch frame | Ring phase on launch | Stock boundary | Cumulative credits |
| --- | ---: | ---: | --- | ---: |
| 1 | 24 | 0° | READY at frame 310 | 7 |
| 2 | 310 | 45° | READY at frame 711 | 10 |
| 3 | 711 | 90.0000025° | READY at frame 931 | 15 |
| 4 | 931 | 135° | VICTORY at frame 1112, 3★ with eight rounds left | 16 |

The observer recorded 31 stock angular signals for each of the first three turns. The final shot credited p03 and reached the first stock verdict with the table still at 135°, after three completed turns. p05 remained on-platform, collidable, undamaged and uncredited. The prefix counts matched the archived Full lab route.

The observer used `profile:null`, and the wrapper isolated each stage in private XDG storage. All 1,189 pinned paths matched before and after. The wrapper removed the private overlay and runtime and released the lease. The raw observer log retains ObjectDB and resource shutdown diagnostics. Lite transfer and a native stock content hash or campaign solution stamp remain unmeasured in this Full study. Campaign integration, map progression and device testing were outside the run.

## Fixed Full words in Lite

The exact four words fired in a separate stock Lite world after authenticating the new ID’s two strict passes. The launch geometry, aim words and prelaunch phases of 0°, 45°, 90° and 135° matched Full at binary32 precision. The Lite credits were `[10, 13, 15, 15]`. Its fourth shot returned to READY after completing the 180° turn, with eight rounds and two eligible products still active and intact, p01 and p05. The fixed prefix finished one credit short. [Raw Lite comparison and portable readback](alpine_prototypes_141_145/level_145-lite-four-shots.tar.gz)

### Guarded fifth shot in Lite

The same four literal Normal inputs scored `[10, 13, 15, 15]` in Lite. After the fourth stock turn, level 145 returned to READY at frame 960 with 15 of 16 required credits, phase 180° and eight rounds. The fifth-shot gate confirmed the retained p05 and p19 center positions and all five stock camera rays named p05. The center hit was 8.016 mm from the frozen aim. The live sweep reported p05 entry at 197.591 ms and no competing hit in the checked 30 mm product and 15 mm world pads. [Guarded Lite route and native stock solution](alpine_prototypes_141_145/level_145-lite-fifth-receipts.tar.gz)

The fifth exact aim `3ea6b4fa3f9146f7bd90cf44` launched at 180°. It first reported p05 at +12 ticks. P05’s destruction supplied the sole new credit at +62. The stock verdict at +75 awarded 3★ after five Normal shots, with 16 credits, seven rounds and no fifth table step. P01 remained on-platform, collidable, undamaged and uncredited. The four-shot Full route had left p05 as its spare.

The Lite observer’s stock hasher produced content key `8d4fde881fa75ba1` and physics key `a143328fb2b1068f`. The bundled `solution_145.json` matches all five actual launch words and the verdict. The campaign solution set was unchanged. One isolated stock import and one Lite observer each exited 0 at source `beb33773239a2bad29eb647cdf6aed69120e27f9`. The previous strict and Full receipts were authenticated offline. Profile state and private save bytes stayed identical, all 1,189 scoped stock files verified, and the private overlay and runtime were removed.

The archive SHA-256 is `8f832dc4277e73442cfdb9abfdc9fda3a78a6ce328c52ccec99ecead6a2935c5`. Extract into an empty directory and run with a checkout containing the pinned Git object.

```sh
sha256sum -c SHA256SUMS
python3 -B tape/run.py readback --repo /path/to/checkout --receipts receipts \
  --manifest-sha256 d9fb1ddcf37c4c1a6413d0bad5ba024a5a12ec33e755c14de724df994f663567 \
  > reproduced.json
cmp readback.json reproduced.json
```

### Portable readback

Archive SHA-256 `8ac9cb42b38b7e87a9a5888e2c88f2cc164a18e677f705009ee7f40d42556e57`. Extract into an empty directory and run with a checkout containing the pinned Git object.

```sh
sha256sum -c SHA256SUMS
python3 -B tape/run.py readback --repo /path/to/checkout --receipts receipts \
  --manifest-sha256 08d4020a8758ebaade61425e424820f3c102fb2d5d6e429e078f77de90fab823 \
  > reproduced.json
cmp readback.json reproduced.json
```
