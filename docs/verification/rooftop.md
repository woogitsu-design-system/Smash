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
