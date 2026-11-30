# Sensitivity of recorded Rooftop aim points

Level 96 cleared 20 targets in nine shots on its recorded full-scene route. With eight small, deterministic changes to that route, it cleared 13–17 targets in nine shots. The game was ready for another shot in every case. Level 98 also missed its target on all eight perturbed routes. The owner skipped the planned Android playtest. Touch-aiming measurements for these levels remain unavailable.

## Results

The exact route is the control for each level. The probe first covered 83, 96 and 98, which had misses in the earlier lite search, plus 86 for comparison. Five other early levels provide context for how common misses are with fixed aim points. Each comparison uses the same eight seeds. A shot can remove several targets and exceed the requirement.

| Level | Goal targets | Exact route: targets / shots | Targets removed for seeds 1 through 8 | Three-star wins / 8 |
|---:|---:|---:|---|---:|
| 81 | 15 | 15 / 6 | 15, 13, 13, 15, 12, 11, 17, 15 | 4/8 |
| 82 | 15 | 15 / 6 | 15, 14, 13, 14, 13, 14, 14, 14 | 1/8 |
| 83 | 13 | 13 / 5 | 13, 10, 11, 12, 12, 11, 12, 13 | 2/8 |
| 84 | 13 | 13 / 6 | 10, 10, 9, 12, 9, 10, 11, 10 | 0/8 |
| 85 | 15 | 15 / 7 | 14, 15, 11, 11, 12, 14, 12, 12 | 1/8 |
| 86 | 11 | 11 / 6 | 11, 11, 10, 11, 10, 10, 10, 10 | 3/8 |
| 87 | 19 | 19 / 6 | 16, 18, 17, 16, 18, 15, 16, 18 | 0/8 |
| 96 | 20 | 20 / 9 | 16, 16, 15, 17, 16, 13, 15, 16 | 0/8 |
| 98 | 12 | 12 / 11 | 7, 10, 10, 8, 10, 8, 11, 11 | 0/8 |

All nine exact routes won three stars. In a perturbed run that reached the goal, the game awarded three stars. In the remaining runs the prescribed shots ran out with the game in READY and zero stars awarded. Further shots or different aim points may still win. These observations measure the sensitivity of one recorded route per level. They provide no estimate of a player's chance of winning.

## Reproduce

Run from the repository root with Godot 4.6 stable and Jolt on Linux:

```sh
tools/sandbox.sh rooftop-probe import
godot --path /tmp/ssbox/rooftop-probe --headless --fixed-fps 60 \
  -s res://tests/gameplay/probe_rooftop_aim.gd
```

The probe loads the recorded Rooftop full-scene routes and starts each run in a fresh LevelSim world, with base cannon energy, no bonus shots and the HUD disabled. Seed 0 replays the unmodified aim points. For seeds 1–8, it resets Godot's RandomNumberGenerator at the start of each route. For each shot it draws one uniform offset for world X, then one for world Y, each in [−0.03, +0.03] metres. World Z stays fixed. The probe stops when the game wins or all the prescribed shots have settled. It reports the number of goal items removed and the actual game state.

The earlier lite-scene search can choose new aim points as the layout changes and has a different shot budget. Its seed numbers identify separate experiments. [Full-scene routes and lite search](rooftop.md)
