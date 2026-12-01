# Diagnostic removal profiles for the two Alpine 41/9105 product orders

The stock lite profiler reported `[13, 17, 19, 20]` for the original order and previously reported `[14, 16, 20]` after swapping `p01` and `p03`. Both profiles exceed the same F5 opening cutoff when scored from their counts. The benchmark rejected the original fixture at F4. The reordered fixture passed F4 and its standalone profile was rejected under the stock F5 rule.

| Fixture | Stock settling and gate disposition | Removal profile | Charged simulations |
| --- | --- | --- | ---: |
| Original order | F4 rejection at both measured endpoints. Profile run separately as a diagnostic. | `[13, 17, 19, 20]` | 275 |
| Reordered | Pass at both F4 endpoints, then F5 rejection from the standalone profile. | `[14, 16, 20]` | 225 |

Both profiler headers show the raw fixture goal of 15, with 20 counted targets. The runtime override uses 20. The target depth of five exceeds both profile lengths, so the gate calculation reads each final entry of 20 and caps it at one below supply, giving 19 for each. The 65% opening cutoff is 12.35, or at most 12 removals. The original opens with 13 and the reordered fixture with 14. For the original, this is a hypothetical F5 rejection after bypassing its F4 stop for the diagnostic. F6 was not evaluated for either profile.

The two exact files contain identical authored product records by ID. They were profiled in separate stock lite runs on Linux/Jolt at fixed 60 FPS, with a six-shot cap, beam width two and three offsets per body. Both used source revision `128dea156f8db2a4bb1b3c5a25e62d11c542a608` and Godot `4.6.stable.official.89cea1439`. Both native processes exited zero and logged a Jolt job-limit warning and shutdown diagnostics.

The original minus reordered counts at the three shared depths are −1, +1 and −1. These are bounded profiler observations from one pair of exact inputs. The comparison leaves the contributions of physics, aim enumeration and search ranking unresolved.

A separate candidate changes which products count toward the goal in the reordered layout. [Goal membership experiment](alpine_9105_target_membership.md)

## Verify the archived results

Run these commands from the repository root to verify the checksums and recompute the comparison from both raw profiles.

```sh
(cd docs/verification/alpine_9105_product_order_profile_neutral && sha256sum -c SHA256SUMS)
python3 -B docs/verification/alpine_9105_product_order_profile_neutral/check.py
```

The verifier binds the comparison to the exact fixtures and their prior stability results. [Original run receipt](alpine_9105_product_order_profile_neutral/terminal.json) · [Frozen protocol](alpine_9105_product_order_profile_neutral/plan.json) · [Reordered profile](alpine_9105_product_order_profile.md) · [Long settling comparison](alpine_9105_product_order_long.md)
