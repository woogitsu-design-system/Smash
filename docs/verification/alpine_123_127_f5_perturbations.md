# Two geometry changes on rejected Alpine openings

Both edits reduced removals from the previous exact aim. A fresh sweep found fewer removals after shifting the foreground crate on 123/9105 and more after moving the left cargo stack on 127/9103. In separate bounded profiles, 123/9105 met the F5 opening limit and reached its quota before the F6 window. The 127/9103 profile still exceeds the F5 opening limit. [Archived opening sweeps and solo traces](alpine_123_127_f5_openings.md)

| Fixture and exact edit | B strict 210 / 1,200 ticks | Fresh generated maximum, archived A → B | Same exact A aim, archived A → B |
| --- | ---: | --- | ---: |
| 123 / 9105 · shift counted foreground crate right 0.10 m | 1.76 / 1.76 mm | 6 → 4 (two ties among 66 B aims) | 6 → 2 |
| 127 / 9103 · move four tagged products as a stack onto the deck | 2.82 / 2.82 mm | 11 → 12 (unique among 87 B aims) | 11 → 5 |

## Foreground crate on 123/9105

The sole fixture change moves `p10` (`wood_crate_small`) in X from 0.23 to 0.33 m. The authored support and effective target membership remain fixed. The rebuilt candidate cleared the stock placement, projected visibility and chapter novelty checks. Minimum target visibility was 0.622 on B and 0.765 in the archived A readback. The strict B stability endpoints matched the archived A readings, with zero damaged or removed and READY. Candidate SHA-256 `bb02c55763ad93b46bd319b4998bebf439e0b707ba03308e65ace974f11c2741`.

The B probe used the six-shot profile horizon and an effective runtime goal of 10. Its generated maximum of four is within the integer limit of five calculated from the **archived** F5 quota of nine. The old exact aim removed two on B. The probe alone does not establish a B profile or F5 verdict. Its first launcher stopped before any Godot call because the stock parser could not import `layout_tool`. The corrected launcher added the pinned parent directory to the import path and recorded its own hash. All three native stages exited zero. The outer execution monitor returned 1 after the launcher emitted its complete terminal record. The raw measured stages and prerequisite checks remain the evidence for the result.

A later standalone stock profile on the same B bytes counted `[4,8,10]` in 228 simulations. The raw goal is eight and the runtime override resolves to 10. The diagnostic calculation for target depth five gives quota nine from the last available count and one target of slack. The opening `4/9` meets the F5 comparison limit. The first count reaching nine comes on shot three, before the F6 window of 4–6. The earlier A profile `[6,8,9,10]` also first reached nine on shot three, a descriptive comparison because A formally stopped at F5. The standalone B profile exited zero. These calculations are profile-only diagnostics. They give no integrated benchmark verdict.

## Detached stack on 127/9103

The selected candidate moves `p08`, `p11`, `p14` and `p17` together to X/Z `(−0.90, 0.00)` m. The internal stack support chain stays intact and `p08` now rests on the deck. The common translation moves the stack down 1.20 m as well as across the deck. The other products and all 13 effective target IDs stay fixed. B passed both strict windows with maximum tilt 0.08°, zero damaged or removed and READY. Both archived A endpoints were 5.28 mm. Candidate SHA-256 `d40acc2a5cb011ce28405a44c884406ffb70ba0f9d4d8821fae534c136a68a00`.

After stability the stock bounded B profile counted `[12,13]` in 145 simulations, compared with A's archived `[11,12,13]` in 192. B's profile has an effective runtime goal of 13. Applying the stock one-target slack at target depth five gives a **computed comparison quota of 12**. The first count of 12 exceeds `0.65 × 12 = 7.8`. In a separate fresh B sweep, a unique generated aim also removed 12, while the exact A aim removed five. There was no calibrated output, F6–F9 qualification or solver search. All four native stages exited zero.

## Laboratory candidates

| Board | Challenge | Measured status |
| --- | --- | --- |
| 124/9105, nine rounds | Separate masts and a percentage goal | Generated F1–F8 and both F9 blocks passed. A separate exact full-scene route won in four shots for three stars. |
| 104/9113, 45° turns | Stepped cargo and changing firing lanes | Both stability windows passed. A separate full-scene route won in four shots for three stars. |
| 123/9105, shifted front crate | Independent masts behind a foreground piece | Both stability windows passed. The profile met the F5 opening comparison and reached quota before F6's window. |
| 127/9103, detached stack | Tagged cargo on a shared gate and a separate stack | Both stability windows passed. The profile opening exceeded F5. |

[Nine-round mast evidence](alpine_123_124_fixed_shortlist.md) · [Stepped turntable evidence](alpine_104_9113_step_turn.md)

## Evidence and scope

Both diagnostics used `437bb94154dd1b8b3c3ca8b369dd7a220776d122`, tree `ef706f67a57364210f9726d0d47d51226df4b738`, and Godot `4.6.stable.official.89cea1439` with Jolt at fixed 60 FPS. The original 123 sweep and profile terminal SHA-256 values are `ca759f0e9fe502caf42891d13b3d6eb306006a2ed03c0a7aac788d0442c653e0` and `1eaaa190f838575ec9b71e2054ff88e364ed7eef7edc68cbf95e7d28f7bdc1f2`. The 127 terminal SHA-256 is `13c930e750265056a7df44ade053817bfd6883ba2b2496c8ced7ddde1e8686fe`. The 123 probe and both profile logs record Jolt job-limit warnings.

The earlier A sweeps and profiles are archive comparators. No A rerun or B contact trace was scheduled in this follow-up. Neither a fixed-aim change nor the finite sweep identifies a collision or occlusion mechanism. The two edits test distinct layouts, with no pooled gate, full-scene or device conclusion.

The archive groups exact fixtures, known aims, static checks and native stage evidence under `123-9105/` and `127-9103/`. The 123 probe and later profile are in separate subdirectories. Portable metadata normalizes host paths. Verify and unpack from the repository root with a writable temporary directory. [Evidence archive](alpine_123_127_f5_perturbations/receipts.tar.gz)

```bash
set -euo pipefail
bundle=docs/verification/alpine_123_127_f5_perturbations/receipts.tar.gz
printf '%s  %s\n' 9449ac654b27af87da4c48e2cc858ae2ffb3a0068831048ca335ef37760f6089 "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
(cd "$archive" && sha256sum -c SHA256SUMS)
```

For native reproduction, use a fresh imported private project at the pinned revision, with the exact B fixture installed at the corresponding lab ID and no campaign shadow. Run strict stock `test_stability.gd` at 210 and 1,200 ticks first, in separate processes with fresh XDG. Run `removal_profile.gd -- LEVEL LEVEL 6` and `probe_first_shot.gd -- LEVEL 6 KNOWN_AIMS_JSON` once apiece with stock environment, using the profile first on 127 and the probe first on 123. Use the frozen array of one A aim for the probe. Preserve the generated and known-aim outputs separately, and remove the private fixture after checking its digest.
