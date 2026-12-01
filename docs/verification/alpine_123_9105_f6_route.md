# Three-shot F6 witness on the shifted Alpine 123/9105 board

One exact sequence cleared all ten targets in three shots in lite. The instrumented stock profile separately reproduced `[4,8,10]` in 228 simulations. The stock calculation gives a quota of nine and places the first crossing on shot three, before F6's 4–6 shot window. The opening count of four is within F5's limit of 5.85.

A follow-up moved two targets off the right mast and retested both the fixed aim sequence and the fresh stock search. [Paired support relocation](alpine_123_9105_paired_support.md)

The fixture shifts the counted foreground crate `p10` right by 0.10 m. Its archived strict 210- and 1,200-tick stability readings were both 1.76 mm. The unshifted fixture's `[6,8,9,10]` profile failed F5 at six removals. [Prior stability, opening sweeps and profiles](alpine_123_127_f5_perturbations.md)

## Exact replay

The profile takes the best exact count at each depth among the bounded search's re-simulated candidates. Those maxima can come from different sequences. The observer retains the stock beam width of two, up to three aim points per eligible body and a six-shot horizon, and emits the returned sequence's aim coordinates as little-endian binary32 words in X, Y, Z order. Separate native processes replayed the one-, two- and three-shot prefixes from fresh lite scenes. They matched the profile counts on this sequence.

| Shot | Exact aim words | First reported product contact | New counted removals | Total |
| --- | --- | --- | --- | ---: |
| 1 | `62d0c43d8094893f25932bbf` | `p10` crate | `p01`, `p05`, `p08`, `p09` | 4 |
| 2 | `e20d163e7a148e3f6ee086be` | `p07` ice pillar | `p02`, `p04`, `p06`, `p07` | 8 |
| 3 | `82ac523f7ddb7a3fa7190c3c` | `p10` crate | `p03`, `p10` | 10 |

Every scheduled shot fired a normal ball. Prefixes one and two returned to READY. The third ended in victory against the ten-target profile override. The crate remained on the board through two shots that reported projectile contact with it. On shot three the tracker recorded the destruction of the right mast's base jar `p03` as the ninth removal, then the destruction of the crate `p10` as the tenth. The projectile reported `p10` as its sole direct product contact on that shot. Contact callbacks report a limited set of bodies and leave the downstream collision sequence unobserved.

## Scope and evidence

The stock profiler overrides the authored goal of eight to all ten counted products. The benchmark computes quota as the profile count at target depth five (or its last available count), capped at one below the effective supply. With the same target roster and stock profiling options, changing the authored goal number leaves the profile objective and this calibration formula intact. A layout change that preserves quota nine would need every profile count through shot three to stay at eight or below and reach nine on shot four or five. The calibration samples no later than shot five, so a first crossing at shot six is outside the possible outcomes under these stock rules.

The profile and three completed replays used source `8d3bfc003ef07a0cbe3924cb8247521c7d3b4a35`, tree `e401c51c9765cb8fd5f578aafe5f9f1c4e32e545`, and Godot `4.6.stable.official.89cea1439` with Jolt at fixed 60 FPS. The exact fixture SHA-256 is `bb02c55763ad93b46bd319b4998bebf439e0b707ba03308e65ace974f11c2741`. The profile and completed replays exited zero with resource diagnostics at shutdown. The profile also recorded a Jolt job-limit warning.

The first launcher stopped after the valid profile because its validation compared the effective goal with the override input of 999. The next launcher stopped before any replay shot because the observer connected to the tracker before initialization. The final launcher deferred observer setup and ran the three fresh replay prefixes from the saved aim words. Calibration, downstream benchmark stages, full-scene behavior and device play were outside the run. [Evidence archive](alpine_123_9105_f6_route/receipts.tar.gz)

Verify the bundle from the repository root. `deferred.terminal.json` records the independent replay counts, removal and contact events, native exits and cleanup.

```bash
set -euo pipefail
bundle=docs/verification/alpine_123_9105_f6_route/receipts.tar.gz
printf '%s  %s\n' b84ebedc0de63bb6eb154e39102010daf4197f530303a64fe3b0e51ae447f441 "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
(cd "$archive" && sha256sum -c SHA256SUMS)
```

For a native repeat, use a privately imported project at the pinned revision and install `fixture.json` at `tests/gameplay/levels/level_9105.json` with the campaign location for that ID vacant. Use the pinned Godot build headless at fixed 60 FPS and a fresh XDG environment for each process. Run `profile.exact.gd -- 9105 9105 6` with `SOLVE_BEAM=2` and `SOLVE_OFFSETS=3`. Run `replay.deferred.gd` separately with the three literal aim prefixes, passing each hex word as one positional argument after `--`.
