# Return Bay's third-shot contacts and credits

On one exact three-aim full-scene sequence, the bouncy and normal projectiles first reported the angled iron screen at the same point. The bounce arm then reported the front-left red jar and received its credit. The normal arm reported the deeper blue can and later also the red jar. It received credit for the can. Both arms ended READY with five removals. The normal arm's red-jar report fails the predeclared bank comparison, which required no normal report of that catcher within its observation window.

## Matched control

Return Bay at lab 9116 is original scratch geometry, separate from the archived lab that used the same slot. The bounce fixture SHA-256 is `bf37e09295828d1039f2725fb67ff63dbfaca0061546b522e04f9c2f086fc8d3`. The normal fixture SHA-256 is `48dc427a0b387216fc239b163feb10552e9cc8fd3ea4cce041c4286bfcfc9543`. Their only decoded difference is the shot-three bounce grant. They use the same ten-body layout, eight counted targets, quota seven, ten rounds and five/eight-shot star limits.

The non-counting iron screen `p01` sits at (0.22, 0.98, −0.05) m with −30° yaw. Front-left red jam `p02` is the catcher, and deeper blue soda `p03` is the reference. Stock placement passed with minimum counted projected visibility 0.407. The shared native aims use exact Float32 coordinates, including shot three's aim on the screen face at about (0.13, 0.98, 0.106) m. The archive carries the frozen authored sketch and aim words.

Both stock strict 210- and 1,200-tick windows on each fixture passed at 0.16 mm endpoint displacement, 0.00° tilt, zero damage and removals, and READY. Both separate two-aim full-scene processes recorded [3,4] with the three bank actors retained within the position and angular bounds. The new three-aim processes independently reproduced their own verified two-aim prefixes.

## Third shot

| Variant | First screen report | Later reported products | Newly credited target | Cumulative |
| --- | --- | --- | --- | ---: |
| Bounce | `p01` at launch +12 physics frames | `p02` at +14 | `p02`, destroyed | 5 |
| Normal | `p01` at launch +12 physics frames | `p03` at +17, then `p02` at +19 | `p03`, removed | 5 |

The two first-contact callbacks reported identical coordinates, approximately (0.19153, 0.96525, 0.13948) m, and the actual balls both had mass 0.45 kg. The intervening bounce sample at launch +13 showed about −9.47 m/s in X and +6.60 m/s in Z, consistent with motion toward the front-left catcher. At the same launch +13 sample, the normal ball's X and Z velocities were approximately −5.50 and −0.51 m/s. The normal trace also reported a platform encounter at the same physics frame as its `p03` report. The samples and callbacks provide ordered observations within a bounded, qualified window. They do not establish exhaustive contacts or which impulses caused removal. The comparison covers the stock variant, which changes both restitution and friction. Neither route reached the quota on these aims.

A follow-up counted the two jam jars on the same geometry and exact aims. The bounce arm won in three shots and the ordinary arm finished one jar short. [Jam-goal comparison](alpine_9116_return_bay_jam_goal.md)

Matched first READY captures after shot three on the original fixtures show which product remains in each arm. [Bounce and Normal camera comparison](alpine_9116_third_ready.md)

## Evidence

The run used source `363168943a6dd57b77c6522ed099ffb427f30f97`, tree `4c322770e742a124f338a1d5f39dd722dff0b59b`, and Godot `4.6.stable.official.89cea1439` with Jolt at fixed 60 FPS. The binary SHA-256 is `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898`. The private project verified all 1,146 scoped Git blobs before and after measurement. Import and all eight native stages exited zero. The receipts include fixture, raw trace and native log hashes, isolated runtime paths, and verification that the temporary fixture, project and caches were removed. The extracted archive's pair/REPRODUCE.md documents the native sequence. [Evidence archive](alpine_9116_return_bay/receipts.tar.gz)

Archive SHA-256 is `05d04f527b590119c50b694835b087a484cf6e45b8a6d21a4975664cbcec3e35`. From the repository root, verify the archive and read the preserved output offline.

```bash
bundle=docs/verification/alpine_9116_return_bay/receipts.tar.gz
printf '%s  %s\n' 05d04f527b590119c50b694835b087a484cf6e45b8a6d21a4975664cbcec3e35 "$bundle" | sha256sum -c -
out=$(mktemp -d)
tar -xzf "$bundle" -C "$out"
(cd "$out" && sha256sum -c RECEIPT_SHA256SUMS && python3 -B pair/run.py verify && python3 -B verify-native.py)
```
