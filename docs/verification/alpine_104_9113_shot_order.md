# Fixed shot-order swaps on stepped Alpine 104/9113

The archived four-aim order reproduced its three-star win on the 45° stepped board. Two frozen swaps of aims two and three completed four prefixes and finished below the quota of 16. The world-space swap counted 14, and the phase-adjusted swap counted 12. [Archived fixture and control route](alpine_104_9113_step_turn.md)

A later lab board paired a fixed table with a 90° turn and measured the product reached by an identical second aim. [Quarter-turn Customs](alpine_9114_quarter_turn_customs.md)

| Full-scene arm, HUD off | Scheduled aims | Cumulative counted removals | At four shots |
| --- | --- | --- | --- |
| Archived control | 1, 2, 3, 4 | `[7,10,15,16]` | Three stars |
| World-space swap | 1, 3, 2, 4 | `[7,10,13,14]` | Two below quota |
| Phase-adjusted swap | 1, aim 3 rotated −45°, aim 2 rotated +45°, 4 | `[7,8,9,12]` | Four below quota |

All arms retained the same 32 bodies, 17 counted targets, quota 16, 12 rounds and 6/9-shot star limits. Aims one and four stayed bit-identical. All three openings counted seven. The world-space route changed its second aim and still counted ten through shot two. Its first count difference appeared at shot three. The phase-adjusted count differed at shot two. The measurements end at shot four on both short routes, out of 12 authored rounds.

## Phase model and replay

The pinned gameplay turns surviving products by a positive 45° about `Arena.PLATFORM_CENTER` after each nonterminal shot and completes the turn before READY. The scheduled launch phases are consequently 0°, 45°, 90° and 135° for a route that reaches all four shots. The phase arm changes the moved aims by the new angle minus the original angle about that center. It computes the rotation in binary64 and rounds the coordinates to binary32 before freezing the proof. The model accounts for table yaw. Product poses still depend on the preceding shots. The stock replay gives prefix counts and the three-star result for the supplied route. The angle reconstruction comes from the pinned game rules. [Turntable fixture and READY behavior](../agents/turntable_lab.md)

All three replays used the stock driver on `4ae66929fbc59a869443dd970c95a0236c228bb8`, tree `1f36378bff1dd6a47469561a698f82e0ef8dcc87`, and Godot `4.6.stable.official.89cea1439` with Jolt at fixed 60 FPS. Separate processes and fresh XDG paths kept the arms independent. Each prefix started in a fresh full scene with the stock two-frame teardown interval before starting the next prefix. The launcher verified 1,142 scoped source files. All three native processes exited zero and emitted ObjectDB and resource diagnostics after their results. The lab fixture and private imported project were removed.

## Evidence and repeat

The bundle includes the exact fixture and binary32 aims, frozen plan, native import and replay logs and offline verification. Its `REPRODUCE.md` has the native commands. From the repository root, verify and unpack the archive into a writable temporary directory. [Evidence archive](alpine_104_9113_shot_order/receipts.tar.gz)

```bash
set -euo pipefail
bundle=docs/verification/alpine_104_9113_shot_order/receipts.tar.gz
printf '%s  %s\n' b63bd8bd15640e016f18b427dfb16d0cff73c9a542e11d0f6db9e576e8d3c80f "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
(cd "$archive" && sha256sum -c SHA256SUMS && python3 -B verify.py)
```
