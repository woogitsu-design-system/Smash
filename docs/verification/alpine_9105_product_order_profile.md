# Removal-profile check on reordered Alpine 41/9105

The exact reordered fixture that passed both stock settling durations failed the F5 opening rule when that rule was applied to a standalone removal profile. The lite profiler reported `[14, 16, 20]` in 225 charged simulations. For a computed gate goal of 19, the opening maximum of 14 exceeds 65% of the goal.

## Profile and gate calculation

This run used the same 32-product fixture as the short and long settling trials. The only array-order change from the original fixture is the exchange of `p01` and `p03`. Its prior measurements were 4.71 mm and PASS at both 210 and 1,200 ticks. The benchmark stops at F4 for the original fixture. [Short settling study](alpine_9105_product_order.md) · [Long settling study](alpine_9105_product_order_long.md)

The stock lite profiler was invoked once with a six-shot cap, beam width two and three offsets per body. The header's `required=15` is the raw fixture goal (75% of 20 counted targets). The profiler runs with a goal override clamped to 20. The profile entries are its best removal counts by depth. The log's rounded coordinates do not provide an exact replay proof.

The benchmark's target depth was five. The profile has three entries, so the goal calculation reads the last entry (20) and caps it at one below the counting supply, giving 19. F5 compares the first count, 14, with `0.65 × 19 = 12.35`. The readback stops at F5. The F6 window would be four to six shots, but the gate is never evaluated for this result.

## Scope

The profile used the pinned Linux Godot `4.6.stable.official.89cea1439` and Jolt at fixed 60 FPS on source revision `128dea156f8db2a4bb1b3c5a25e62d11c542a608`. The native process exited zero. Its log includes a Jolt job-limit warning and ObjectDB and two-resource shutdown diagnostics.

The recorded result applies stock gate arithmetic to one native profile and stops with the F5 rejection. A separate diagnostic profile examines the original fixture after its F4 rejection. [Comparison of both orders](alpine_9105_product_order_profile_neutral.md)

## Verify the archived results

Run these commands from the repository root to verify the checksums and recompute F5 from the raw profile log.

```sh
(cd docs/verification/alpine_9105_product_order_profile && sha256sum -c SHA256SUMS)
python3 -B docs/verification/alpine_9105_product_order_profile/check.py
```

The verifier links the raw profile to the exact fixture and its prior long stability result by hash. [Raw profile](alpine_9105_product_order_profile/profile.log) · [Run receipt](alpine_9105_product_order_profile/terminal.json) · [Frozen protocol](alpine_9105_product_order_profile/plan.json)
