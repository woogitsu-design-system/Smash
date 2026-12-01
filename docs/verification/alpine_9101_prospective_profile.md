# A prospective no-cutoff profile on Alpine 122/v0/9101

The stock full profile and the early-rejection observer recorded the same five removal counts, `[6, 8, 9, 11, 12]`, and the same ordered lists of products remaining at every depth. Each charged 577 simulations. The observer never triggered the cutoff. The stock profile passes F5 and F6 under the benchmark rules.

The fixture was chosen before generation or physics measurements. Seed 122 followed the previous 120–121 study, and 9101 was the lowest v0 level ID with a preassigned target depth of at least four. The raw fixture passed both stock no-shot F4 checks at 2.50 mm, at 210 and 1,200 ticks. The stock profiler and observer then ran in separate headless lite processes with fresh user data. Both used five shots of profile ammo, a depth limit of five and an effective profiling goal of 12. The observer checked the early-rejection condition after each completed depth where it could skip further scheduled work.

## Why the profile continues

With 12 counted targets and target depth four, the early cutoff requires at least 11 removals before depth three. The first two counts were six and eight. The stock goal formula reads the depth-four count of 11 and keeps at least one target of slack, giving 11. The opening count of six is within the F5 limit of 7.15, and the first count reaching 11 occurs at depth four, inside the F6 window of three to five shots. These passes come from the full stock profile and its gate readback.

The earlier 104/9101 case was selected from archived profiles with a known early rejection. On that fixture a two-depth cap reproduced the archived prefix. This prospective run used a newly generated fixture and measured the observer's behavior through a complete profile. The matching simulation counts cover this one fixture. [Earlier two-depth profile](alpine_9101_early_profile.md)

The measured source was `039f9995e66c93a16b0fd46ac566f11c4f9abe80`, with Linux/Jolt and Godot `4.6.stable.official.89cea1439` at fixed 60 FPS. Both profile processes exited zero and logged a Jolt job-limit warning and shutdown diagnostics.

## Verify the archived results

Run these commands from the repository root to verify the stability receipts and recompute the comparison from both profile logs.

```sh
(cd docs/verification/alpine_9101_prospective_f4 && sha256sum -c SHA256SUMS)
(cd docs/verification/alpine_9101_prospective_profile && sha256sum -c SHA256SUMS)
python3 -B docs/verification/alpine_9101_prospective_profile/check.py
```

The verifier checks fixture identity and confirms that reversing the observer patch recovers the stock solver bytes. It then compares the two recorded profiles. [Stability receipt](alpine_9101_prospective_f4/terminal.json) · [Profile receipt](alpine_9101_prospective_profile/terminal.json) · [Frozen protocol](alpine_9101_prospective_f4/plan.json)
