## Private slot 141 · Screen and Gap

The private fixture reused lab 9234 in the existing Alpine scene with only its top-level ID changed to 141. The three products, removal quota of two, four Normal rounds and 2/3 shot caps for 3★/2★ stayed the same. The fixture loaded through the `data/levels/level_141.json` fallback, outside the unchanged 140-level campaign index. [Sealed inputs, native logs and readback](alpine_prototypes_141_145/level_141-receipts.tar.gz)

The four native stages each exited 0 on Linux Godot 4.6 build `89cea1439` at source `4ad75d0b82f9197d4c43ae4a8cd89bcc3231d7a6). They were one stock import, strict 210, strict 1,200 and the dual-mode observer. Both strict checks retained all three products at READY, with 0.00 mm maximum displacement, 0.00° maximum tilt and no removal or damage.

| Shot | First report and credit in both modes | Measured boundary |
| --- | --- | --- |
| Screen | p01 first, destroyed and credited at +10 ticks | READY at +56 ticks, p01 sole credit and physically absent, three rounds left |
| Rear | p02 first, destroyed and credited at +14 ticks | 3★ at +148 Full / +61 Lite, final mask p01/p02, two rounds left |

In both modes, the center ray and four cardinal rays at the rear aim hit p01 before the screen shot and p02 at the sole-credit READY boundary. p02 and p03 showed no movement or damage in the sampled first-shot trace. At both first verdicts, p03 stayed on-platform, collidable, undamaged and uncredited. The launches and first-contact and credit timing reproduced the original measured route in each mode.

**Native stock hash.** The observer returned the exact 141 content hash `89255c5c5e099cc6` and physics hash `a143328fb2b1068f`. The archive contains the independently replayed Lite solution candidate as `solution-row.json`. The campaign solution set was unchanged.

Both worlds used `profile:null`. The isolated autoload save digest and empty progression matched before and after the replays and hash measurement. All 1,189 pinned paths matched before and after, and the private overlay and runtime were removed. The raw logs retain startup and shutdown diagnostics. Campaign integration, map progression and device testing were outside the run.

### Portable readback

Archive SHA-256 `b46fe3f4908bc19342b6bb1b6fe46f4d2719fb444dae72fc09cab77dff32d49f`. Extract into an empty directory and run with a checkout containing the pinned Git object.

```sh
sha256sum -c SHA256SUMS
mkdir frozen
tar -xzf frozen-tape.tar.gz -C frozen --strip-components=1
python3 -B frozen/run.py readback --repo /path/to/checkout \
  --manifest-sha256 911efca28fe4b60cafc22de7b1b2fc405c342c98eb5787b226e31e13e9cfec0d \
  --receipts receipts > reproduced.json
cmp READBACK.json reproduced.json
```
