# Goal membership and the opening count on reordered Alpine 41/9105

Exchanging two counted targets for two other products preserved both measured stability passes on reordered 41/9105. The fresh lite profile opened with 13 removals, one fewer than the earlier profile of the same product order. It still exceeded the F5 cutoff of 12.35 at a computed goal of 19.

The candidate removes `p05` and `p12` from the counted set and adds `p30` and `p31`. The two exact inputs have the same 32 product records apart from those four `counts_for_goal` flags, including the same poses and reversed product order. They each count 20 targets and have an authored goal of 15.

## Archived arithmetic and fresh measurements

Before the new run, applying the proposed membership to the earlier profiles' saved remaining-product lists gave `[12, 16, 20]` for the reversed order and `[12, 17, 19, 20]` for the original order. This arithmetic assumes the saved per-depth outcomes. The fresh profiler recorded `[13, 16, 20]` for the candidate in 225 charged simulations. The prior reversed input reported `[14, 16, 20]` in 225. The fresh opening therefore removed one fewer counted target than the prior reversed run and one more than its fixed-list retally. [Earlier comparison of both orders](alpine_9105_product_order_profile_neutral.md)

Both candidate F4 checks passed at 4.71 mm, at 210 and 1,200 ticks. Each raw log is byte-identical to the earlier reversed-order log at its corresponding duration. The run then applied the stock benchmark arithmetic to the standalone native profile. The profile uses a runtime goal override of 20. The target depth of five exceeds its measured length, so the gate calculation reads the final count of 20 and caps it at 19. F5 rejects 13 against `0.65 × 19 = 12.35`. The readback stops before F6.

The three stages used separate headless stock Godot processes with isolated user data in one private imported project, on Linux/Jolt at fixed 60 FPS. The measured source was `128dea156f8db2a4bb1b3c5a25e62d11c542a608` with Godot `4.6.stable.official.89cea1439`. All native stages exited zero. The profile log contains a Jolt job-limit warning and shutdown diagnostics.

The outcome covers one exact membership exchange and ends at the F5 rejection. It leaves the source of the profile difference unresolved.

A separate candidate changes the depth of two rear columns on this fixture. [Rear-column depth experiment](alpine_9105_rear_depth.md)

## Verify the archived results

Run these commands from the repository root to verify the checksums, recompute the gate decision from the native logs, and reproduce the archived arithmetic.

```sh
(cd docs/verification/alpine_9105_target_membership && sha256sum -c SHA256SUMS)
python3 -B docs/verification/alpine_9105_target_membership/check.py
```

The verifier links the candidate to both prior stability logs and the two earlier removal profiles. [Exact candidate](alpine_9105_target_membership/candidate.json) · [Run receipt](alpine_9105_target_membership/terminal.json) · [Frozen protocol](alpine_9105_target_membership/plan.json)
