# Lab 9243 · a screen clear without scoring

A private Alpine fixture changes only the lab ID and foreground p01’s counting flag from Screen and Gap 9234. The rear jar p02 and side can p03 are both required. On the exact 2/2 goal with four Normal rounds, one Full A→B→C course went 0→1→2 and earned 2★ after three shots. The separate blocked control fired once. [Original counted-screen comparison](lab_screen_and_gap_9234.md)

| Fresh arm and literal | First reported product and physical outcome | Settled score |
| --- | --- | --- |
| Blocked B · `bf1615553f81605cbeb0ea9e` | p01 first, structurally destroyed and physically cleared | READY 0/2, three rounds |
| A · `bec28f5c3faa3d713f3d70a4` | p01 first, structurally destroyed and physically cleared with no credit callback | READY 0/2, three rounds |
| Open B · `bf1615553f81605cbeb0ea9e` | p02 first and sole structural credit. Both p01 and p02 were gone with no active collider at READY. | READY 1/2, two rounds |
| C · `3f0edc243f8905593df4c874` | p03 first at frame 272 and sole non-destruction credit at 312. The stock victory callback at 412 had both credits. | VICTORY 2/2, 2★, one round |

The two B launches used identical exact muzzle and velocity words. In the initial board the center and four cardinal rays selected p01. After A they selected p02, 4.442 mm from the frozen rear aim at the center sample. P02 and p03 showed zero sampled pose drift through A. P03 also stayed undamaged and at its initial pose through B. C was gated on its sole active collider, five p03 rays, a valid literal solve and the checked stock swept corridor. Its center sample was 0.039 mm from the aim. The final state still held p03’s active collider after tracker credit. The fixed course establishes this route and contact switch. Other shot orders and minimum shot counts remain unmeasured.

## Native custody and offline readback

V2 passed both strict windows at 0.00 mm maximum displacement, then Godot rejected the observer’s duplicate local name before any scene or shot. V3 changed that name, passed both strict windows again at 0.00 mm, and ran the two Full arms once. Its four native stages exited zero. The first Python readback rejected the honest pre-C camera Z sample against its one-kick recoil bound, preserving the original operational terminal and all native logs. The separate offline reader rechecked those exact bytes. Stock camera recoil adds one per accepted shot, caps at 1.5 and decays by real time rather than by physics ticks. Before C the measured Z offset was 91.245 mm within its justified two-kick 112.5 mm ceiling. The one-kick check, actual ray/sweep checks and verdict-tick credit checks remain in force. [V2 parser-stop archive](lab_zero_credit_preparation_9243/v2-parse-stop.tar.gz) · [Unchanged V3 native archive](lab_zero_credit_preparation_9243/v3-native-raw.tar.gz) · [Offline regrade](lab_zero_credit_preparation_9243/v3-offline-regrade.tar.gz)

From the repository root, verify and reproduce the offline result with only Python and the pinned Git object available.

```bash
bash -euo pipefail <<'SH'
repo="$PWD"
dir="$repo/docs/verification/lab_zero_credit_preparation_9243"
out=$(mktemp -d)
tar -xzf "$dir/v3-offline-regrade.tar.gz" -C "$out"
cd "$out"
sha256sum -c SHA256SUMS
python3 -B regrade.py "$dir/v3-native-raw.tar.gz" "$repo" | cmp - REGRADING.json
python3 -B regrade_qa.py
SH
```
