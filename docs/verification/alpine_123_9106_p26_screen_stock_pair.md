# Fixed replay of C’s independent 9106 stock pair

The screened C layout reproduced its own stock route in a fixed lite replay. Two Normal shots gave a settled credit prefix of `[2,6]`. The prior replay on the same C fixture gave `[2,3]` with the different pair found on B. Both big-endian float32 XYZ aim words changed. C’s independent stock search reached quota five in two shots and failed F6. [Prior fixed B pair on C and independent C stock search](alpine_123_9106_p26_screen.md)

| Shot | Earlier B aim tested on C | Independent C aim | First reported product in C stock-pair replay | C tracker credits in order |
| --- | --- | --- | --- | --- |
| 1 | `be8a3d703f7fffff3f28f5c3` | `bea669cf3f7ffe8b3d241c4a` | p25, frame 33 | p25 f96, p01 f115 |
| 2 | `be34c2d23f7ff875bdf4b3af` | `beb9caed3f7ff755be8429c8` | p02, frame 388 | p02 f437, p04 f516, p03 f526, p05 f613 |

The shot-two gate let the second Normal shot fire on the first READY callback at frame 376 with exactly p01 and p25 credited. VICTORY followed at frame 670. The second shot on C with B’s older pair had first reported p26 and credited p04 only. In this replay with C’s own pair, p02 was the first reported product on the quota-crossing shot, falsifying the predeclared p04-or-p09 criterion.

The projectile’s `body_entered` stream recorded p25 f33, p26 f37, p02 f46 and f57, and p03 f73 on shot one. On shot two it recorded p02 f388 and p01 f424. The first sampled shot-two thresholds were p02 at f389, p09 at f418, p05 at f420 and p04 at f457. p25 was already gone at launch. p26 stayed below its sampled thresholds through the end boundary. These logs establish the reported contact and movement sequence for this exact replay.

The sealed source was `fa4aa09d4d235b2117c5f95274aa715723d46b7e` with Godot `4.6.stable.official.89cea1439` at fixed 60 FPS. The tape authenticated the two earlier C strict passes and ran one private import and one fixed observer. Offline readback checked the raw receipts, private scope release, overlay removal and all 1,179 pinned paths before and after the replay.

| Evidence | SHA-256 |
| --- | --- |
| C fixture | `6dafd7dc57519c8411b050541bf5163b80026748d7caf1c70ae4fbe8cf64ca83` |
| V2 manifest | `478a33754719d040b624f965a1da4343d6f2f3def3cf71413d0aa8f5db6e9f95` |
| `receipts/replay/native.log` | `6073c32693c49bff063918283d89a1e36343d8ad07877e084827710ed9bc2bb3` |
| `receipts/terminal.json` | `ade17881aa4a462ec6b11002928e3df03dfdf22bac0b4e03cb143a6afa1e1d61` |
| Measured archive (215,408 bytes) | `ecc8c5bf65705c9b161971b8b4929cac23f0ec61aaf478d5de820b18edd6f545` |

From a fresh extraction, set `REPO` to a checkout containing the pinned source object. The readback command uses the archived logs.

```sh
sha256sum -c SHA256SUMS
mkdir tape
tar -xf freeze/C-stock-pair-v2.tar.gz -C tape
(cd tape && sha256sum -c SHA256SUMS)
python3 -B tape/run.py readback --repo "$REPO" --receipts "$PWD/receipts" \
  --manifest-sha256 478a33754719d040b624f965a1da4343d6f2f3def3cf71413d0aa8f5db6e9f95
```

[Sealed observer, exact fixture and native receipts](alpine_123_9106_p26_screen/stock-pair-receipts.tar.gz)
