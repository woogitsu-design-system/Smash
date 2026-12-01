# Rear-column depth and the opening count on Alpine 41/9105

Moving two rear columns on the reordered 41/9105 membership fixture produced two stability passes at 4.71 mm and raised the fresh lite opening count from 13 to 15. The candidate still failed the stock F5 opening rule at a computed goal of 19.

## Authored two-column change

The candidate moves two complete columns, `p22/p26/p30` and `p23/p27/p31`, from Z = −0.45 m to −0.56 m. The edit changes only those six Z coordinates. The product order, counting flags and other fixture fields match the baseline. Both fixtures count 20 targets and have an authored goal of 15.

The stock Alpine generator chooses one `back_z` for the whole rear rank. The candidate uses one of those depth values for the two selected columns while the other rear columns stay at −0.45 m. It is an authored mixed-depth fixture.

## Stability and profile results

| Fixture | F4 at 210 ticks | F4 at 1,200 ticks | Fresh lite profile | Charged simulations |
| --- | ---: | ---: | --- | ---: |
| Archived membership baseline | 4.71 mm · pass | 4.71 mm · pass | `[13, 16, 20]` | 225 |
| Authored mixed-depth candidate | 4.71 mm · pass | 4.71 mm · pass | `[15, 17, 19, 20]` | 233 |

The two candidate stability logs match the corresponding baseline logs byte for byte. Both candidate endpoints report READY with zero damaged, missing or removed products. At the three depths common to both profiles, the candidate minus baseline differences are +2, +1 and −1. The profiles are bounded measurements, and each depth's remaining-product list has its own search context.

The profile ran with a six-shot cap and an effective runtime goal of 20. Applying the stock goal formula for target depth five gives 19 from the candidate's final count of 20. Its opening count of 15 exceeds `0.65 × 19 = 12.35`. The standalone readback ends at F5, before F6.

The candidate stages ran in three separate headless Godot processes with isolated user data in one private imported project, using Linux/Jolt at fixed 60 FPS. The measured source was `128dea156f8db2a4bb1b3c5a25e62d11c542a608` with Godot `4.6.stable.official.89cea1439`. All stages exited zero. The profile log contains a Jolt job-limit warning.

The comparison covers one selected geometry and an archived baseline. It leaves the causes of the profile difference unresolved. [Target membership baseline](alpine_9105_target_membership.md)

## Verify the archived results

Run these commands from the repository root to verify the checksums and recompute the comparison from the native logs.

```sh
(cd docs/verification/alpine_9105_rear_depth && sha256sum -c SHA256SUMS)
python3 -B docs/verification/alpine_9105_rear_depth/check.py
```

The verifier checks the six coordinates against the exact comparison fixture before reading the stage logs. [Exact candidate](alpine_9105_rear_depth/candidate.json) · [Run receipt](alpine_9105_rear_depth/terminal.json) · [Frozen protocol](alpine_9105_rear_depth/plan.json)
