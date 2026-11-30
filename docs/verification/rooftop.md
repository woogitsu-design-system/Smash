# Rooftop Fair verification

Campaign levels 81–100 were checked with Godot 4.6 stable and Jolt on Linux. The full-scene replay and the seeded aim-jitter search answer different questions.

## Replay the full-scene solutions

From the repository root, run:

```sh
tools/sandbox.sh evidence import
godot --path /tmp/ssbox/evidence --headless --fixed-fps 60 -s res://tests/gameplay/replay_rooftop_real.gd
```

The runner loads each campaign level in order through LevelSim, with scenery, debris and VFX enabled and the HUD disabled. It fires the world-space aim points in `tests/gameplay/rooftop_real_shots.json` using the base cannon. Success requires victory and three stars on all 20 levels. A failed replay returns a nonzero process status. Default CI checks the stored solution hashes. The opt-in slow replay uses the separate lite-scene solutions.

## Repeat the seeded aim-jitter search

After the import, run:

```sh
for seed in 1 2; do
  SOLVE_JITTER=.03 SOLVE_EXTRA=1 SOLVE_SEED="$seed" \
    godot --path /tmp/ssbox/evidence --headless --fixed-fps 60 -s res://tests/gameplay/slow_solvability.gd \
    -- 81 100 "/tmp/rooftop-jitter/$seed"
done
```

These independent lite-scene searches use a beam width of 3, 5 candidate offsets and a uniform aim offset of up to ±0.03 m on each of the x and y axes. Each search may spend one shot beyond the three-star threshold to reach victory. A search that exhausts its budget without finding a win contributes a miss. The two seeds sample the solver’s sensitivity to aim perturbations.

## Recorded results

The full-scene replay and jitter runs used campaign commit `9df4e9f`. All **20/20** full-scene replays achieved three stars. With jitter, **35/40** searches found a win within the extra-shot allowance, including **33/40** three-star results. The solver exits nonzero for both a two-star win and a miss. In the table, wins show shots fired and stars earned. Misses show the best number removed against the goal.

| Level | 3★ limit | Full-scene 3★ shots | Jitter seed 1 | Jitter seed 2 |
|---:|---:|---:|---|---|
| 81 | 6 | 6 | 3 (3★) | 4 (3★) |
| 82 | 6 | 6 | 3 (3★) | 3 (3★) |
| 83 | 6 | 5 | miss (12/13) | 4 (3★) |
| 84 | 6 | 6 | 6 (3★) | 5 (3★) |
| 85 | 7 | 7 | 5 (3★) | 5 (3★) |
| 86 | 7 | 6 | 6 (3★) | 6 (3★) |
| 87 | 7 | 6 | 7 (3★) | 6 (3★) |
| 88 | 8 | 7 | 8 (3★) | 5 (3★) |
| 89 | 8 | 8 | 7 (3★) | 6 (3★) |
| 90 | 9 | 9 | 6 (3★) | 5 (3★) |
| 91 | 7 | 7 | 4 (3★) | 5 (3★) |
| 92 | 7 | 6 | 7 (3★) | 7 (3★) |
| 93 | 8 | 7 | 5 (3★) | 5 (3★) |
| 94 | 9 | 8 | 10 (2★) | 8 (3★) |
| 95 | 9 | 8 | 7 (3★) | 10 (2★) |
| 96 | 9 | 9 | miss (18/20) | miss (17/20) |
| 97 | 9 | 8 | 8 (3★) | 7 (3★) |
| 98 | 11 | 11 | miss (11/12) | 9 (3★) |
| 99 | 11 | 11 | 7 (3★) | 8 (3★) |
| 100 | 11 | 11 | 11 (3★) | miss (24/26) |

After the turntable integration at `1406b7f`, a second full-scene replay also passed 20/20. Godot reported resources still in use during headless shutdown after printing the replay results.

A follow-up full-scene probe perturbed the recorded aim points on nine levels. All nine exact routes won three stars. Of 72 perturbed routes, 11 reached victory and 61 ended with ammunition remaining. [Per-level results and reproduction](rooftop_fixed_aim.md)
