# Alpine generator v0

Run from the repository root with Python 3.10+; choose an empty output directory outside the checkout.

```sh
python3 tools/gameplay/gen/alpine_lab.py --seed 41 --out /tmp/alpine-41
python3 tools/gameplay/layout_tool.py build --recipes tools/gameplay/gen/chapter_03.py --out /tmp/alpine-rebuild
```

The first command generates 20 lab layouts with IDs 9100–9119, their editable chapter recipe, and `generation.json`. The second rebuilds the checked-in seed-41 recipes. The generator uses Alpine products in towers with 22–40 pieces, including ice structures, stacked luggage, foreground singles and counting or non-counting freight. Each recipe identifies its seed, grammar draw and solver-shot target.

Filters 1–3 check the layout-tool warnings, size, wood and goal slack, projected goal visibility, and structural diversity. Visibility uses the reference 9:16 Alpine gameplay camera and nearer projected bounding rectangles. The novelty signature compares the 12×16 front material grid, 8×8 footprint, material-by-height histogram and structural features. Distance weights are 40%, 25%, 25% and 10% respectively. The recent, chapter and global thresholds are the 20th percentile of consecutive human layouts, the 5th percentile of within-chapter pairs and the 1st percentile of all pairs in levels 1–60. The global reference stays at levels 1–80 so adding chapters preserves the seeded experiment. The lab chapter's lower-triangular distance matrix is in each entry's `chapter_distances`.

## Paired test for deeper goals

```sh
python3 tools/gameplay/gen/alpine_lab.py --seed 41 --grammar spread --out /tmp/alpine-41-spread --benchmark
python3 tests/gameplay/test_spread_grammar.py
```

The default grammar is `v0`. With `--grammar spread`, the generator first builds the same 20 v0 layouts. For shot targets of five or more with fewer than two counting pieces per target shot, it tries counting cargo at the top of the rear stacks and up to two extra foreground pieces. A proposal must add at least two counting pieces, leave at least one more counting piece than the shot target, and pass the original layout, visibility and novelty checks against the campaign and the entire chapter. Extra foreground pieces must stand on the table. If no proposal passes, the original level is retained. After the chapter is assembled, an added single can move to the midpoint of a wider gap on its row. This extra proposal must increase its clearance and pass the same filters against the final neighbors.

For the same seed, each slot keeps its original goal type, shot target and v0 `draw` count. In `generation.json`, `rejected` and `levels[].draw` describe the v0 search. The separate `mutations` list records each slot's extra proposal attempts and whether one was accepted. When a midpoint is tried, its attempt is included in the slot total and the coordinates and verdict appear in `spacing_proposal`. Compare native gate results by level ID. For the measured slots, `benchmark.json` records the base draws as `attempted_draws`, extra proposals as `mutation_attempts`, their sum as `total_proposals`, and the end-to-end yield as `pass_fraction_of_proposals`.

Each mutation row records the ordinary Spread attempts in `spread_outcomes`. The `proposals` counters record the first outcome for every initial proposal. They use `gate_1` for the combined layout and quota checks, `gate_2` for visibility, `target_supply` for the additional Spread target minimum, `not_grounded` for an added piece with a support, `novelty` for a diversity rejection, or `accepted`. The `spacing` field uses the same outcomes when a midpoint is tried and is null otherwise. The existing `attempts` total also includes attempts from separately requested geometry amendments.

### Try one additional ground target

Add `--ground-target ID` to a spread run to try one extra counting piece on a selected board. The generator copies the foremost counting product and tries free-standing positions from the farthest to the nearest counting neighbor. Every proposal must pass the whole chapter’s static checks. If no position qualifies, the original board is kept.

```sh
python3 tools/gameplay/gen/alpine_lab.py --seed 17 --grammar spread --ground-target 9103 \
  --benchmark --level 9103 --out /tmp/alpine-17-ground
```

`--ground-target` selects the board to change. `--level` selects the board to measure. The `ground_target` entry in `generation.json` records the original and resulting fixture hashes, product, attempts, rejections and final choice. The selected slot’s mutation count includes every placement tried. A resumed benchmark inherits the original choice. [Paired measurements and full-scene routes](../../../docs/verification/generator_ground_target.md)

Use `--relocate-target ID` with the spread grammar to move one existing counting product while preserving the board’s product count, goal and ammunition. The generator selects a counting product that supports no other piece and is closest to another target. It tries progressively less isolated deck positions on a 10 cm grid. The first position that improves clearance and passes layout, visibility and whole-chapter novelty checks is kept. If all positions fail, the generated level keeps its original bytes.

```sh
python3 tools/gameplay/gen/alpine_lab.py --seed 105 --grammar spread --relocate-target 9103 \
  --benchmark --level 9103 --out /tmp/alpine-105-relocated
```

The `relocate_target` record in `generation.json` includes the donor, both raw fixture hashes, attempts and rejection counts. The benchmark charges each attempted move to its selected slot. A resumed run inherits the saved amendment. [Paired seed-105 benchmark](../../../docs/verification/alpine_relocation_105.md)

Add `--relocation-budget N` to `--relocate-target` to try at most N ranked positions for that one board. Every position counts, including one rejected by the footprint precheck. The generator keeps the first legal move. When the limit expires before a legal move, the ordinary spread fixture is used.

```sh
python3 tools/gameplay/gen/alpine_lab.py --seed 113 --grammar spread --relocate-target 9106 \
  --relocation-budget 24 --benchmark --level 9106 --out /tmp/alpine-113-cap24
```

The `relocate_target` entry records the requested `budget`. Its `budget_exhausted` flag is true when the limit leaves ranked positions untried and no move was accepted. An unsuccessful search that examines the entire candidate list has `budget_exhausted: false`. A resumed benchmark inherits the stored budget. If the command supplies a budget on resume, it must match the stored value.

### Shift one grounded target along X

Use `--shift-target-x ID ITEM OFFSET_MM` with `--grammar spread` to try one signed offset in world X, in increments of 0.1 mm. Choose an effective target that rests on the table and supports no other product. It must still be a grounded leaf after the shift. The candidate must differ only in the selected item's X position and must pass F1–F3, including visibility and whole-chapter novelty. A static rejection keeps the baseline fixture and records the result in `generation.json`.

```sh
python3 tools/gameplay/gen/alpine_lab.py --seed 123 --grammar spread \
  --shift-target-x 9105 p10 +100 --out /tmp/alpine-123-9105-shift
```

This command reproduces the measured crate shift on 123/9105. The separate removal profile met the F5 opening threshold and reached its quota before the F6 window. [Measured geometry comparison](../../../docs/verification/alpine_123_127_f5_perturbations.md)

Choose at most one geometry amendment from `--shift-target-x`, `--ground-target` and `--relocate-target`. The shift can be combined with `--cap-shots`. Resume inherits the saved amendment. If you resupply the shift on resume, the level ID, item ID and normalized offset must match.

The optional first-shot probe fires every opening point from the bounded profile search in its own fresh simulation. It can also replay known aim points at full precision. [Audit of 11 accepted boards and three comparison fixtures](../../../docs/verification/generator_first_shot_sweep.md)

## Cap ammunition on one lab board

Use `--cap-shots ID N` to lower the base ammunition of one generated board. It works with either grammar and can be combined with a geometry amendment. `--cap-shots` selects the board to change. The separate `--level` option selects the board to measure in a benchmark.

```sh
python3 tools/gameplay/gen/alpine_lab.py --seed 124 --grammar spread --cap-shots 9105 9 \
  --benchmark --level 9105 --out /tmp/alpine-124-9105-cap9
```

Choose `N` at least as large as the board's two-star limit and below its original base ammo. The original star limits and target-depth window govern the amended board. If ammo equals the two-star limit, every win earns at least two stars.

The `cap_shots` entry in `generation.json` records `id`, `original` and `shots`. A geometry amendment's fixture hash describes its result before the cap is applied. Resume inherits the saved cap. If you supply `--cap-shots` on resume, both the ID and ammo must match the saved values.

## Report nominal center access

Run the optional report on an existing generation directory. Omit `--level` to report every final board listed in `generation.json`.

```sh
python3 -B tools/gameplay/gen/access_report.py /tmp/alpine-41-spread --level 9100 > /tmp/access.json
```

The report reads the serialized fixtures and prints JSON to stdout. It describes fixed Alpine layouts using the stock platform and upright box or cylinder colliders. Each eligible product gets a nominal 540×960 center ray and four cardinal rays at ±4 pixels. When all five first hit that product, the report samples a stock Normal-sized sphere at 1 ms intervals through 350 ms using a continuous low arc and a gravity-first 60 Hz chord model. It reports an earlier blocker only when both models find the same unique first blocker at least 8 ms before the target sample.

The samples use a nominal camera and frozen geometry. A target time beyond the first overlap describes the unimpeded path. These estimates leave generator filters and fixture bytes unchanged. Use native replay to measure actual contacts, credits, and scores. [Model audit on seeds 141–149](../../../docs/verification/spread_141_149_access.md)

## Measure pass rate with Godot 4.6

```sh
python3 tools/gameplay/gen/alpine_lab.py --seed 41 --out /tmp/alpine-41-full --benchmark
python3 tools/gameplay/gen/alpine_lab.py --seed 41 --out /tmp/alpine-41-smoke --benchmark --limit 1
```

The benchmark synchronizes a dedicated, locked sandbox with the project's import helper and runs one Godot process at a time. Repeated runs reuse its import cache. The strict stability gate compares each surviving body’s center with its authored position after 210 no-shot physics ticks (3.5 seconds at 60 Hz). The largest 3D displacement at that final sample must be at most 10 mm. One level per 20 also receives a 1,200-tick check. [Endpoint and peak displacement measurements](../../../docs/verification/settle_trajectory.md)

A removal profile supplies the required count at the target depth with one piece of slack. The strongest first shot found by the sampled removal profile must remove at most 65% of the requirement and the earliest qualifying profile shot must fall within one shot of target. The benchmark solves the calibrated level with the base cannon and verifies the 3-star result by replaying the recorded line. Replaying every prefix measures consecutive zero-progress shots on that line.

To keep the exact aims from a fresh benchmark, set `PROFILE_WITNESS=1` for the scheduled run. Choose a private sandbox and an empty output directory.

```sh
PROFILE_WITNESS=1 python3 -B tools/gameplay/gen/alpine_lab.py --benchmark \
  --seed "$seed" --grammar "$grammar" --level "$id" --sandbox "$sandbox" --out "$out"
python3 -B tools/verification/solver_depth.py --stock-profile "$out"
```

The benchmark writes the witness to `$out/$id/profile.log` even when F5 or F6 rejects the fixture. The offline report computes the quota and first crossing from the recorded benchmark and fixture. Keep the fixture, benchmark summaries and original profile log together. A completed resume keeps its previous profile log, so enable capture on the initial measurement. [Reproduced ice-lintel profile](../../../docs/verification/alpine_123_9106_ice_lintel_profile.md)

For a standalone profile in an imported private project, pass the same environment variable to Godot.

```sh
PROFILE_WITNESS=1 godot --headless --path "$sandbox" --fixed-fps 60 \
  -s res://tools/gameplay/removal_profile.gd -- 9105 9105 6
```

The `PROFILE_WITNESS` JSON line includes the raw fixture digest, profile settings and one exact replay per recorded depth. Ties keep the first maximum. Depths may come from different routes, so use one row's complete `shots` array when reproducing a witness. `shots` stores the queued XYZ aim points, `shots_used` counts the shots that actually fired, and `required` is the effective override to clear every counted product. The benchmark computes its quota separately from that profile. [Three-shot crate route](../../../docs/verification/alpine_123_9105_f6_route.md) · [Separated-ice pyramid result](../../../docs/verification/alpine_129_9106_pyramid.md)

For v0, `benchmark.json` records the first failed gate per candidate and two denominators: all seeded draws and the subset reaching physics validation. The limit selects the first N structural survivors. Each candidate's subdirectory contains stage logs and, upon calibration, its rebuildable `recipe.py` and matching level JSON. A successful solve also writes exact shot coordinates and hashes. Engine errors and timeouts are recorded separately. These lab measurements cover filters 1–8; the real-scene, jitter and phone checks belong to later validation.

To measure one lab ID, use `--level` in place of `--limit`. Generation still writes the full chapter. For example, these commands measure 9107 and then add 9112 to the same report:

```sh
python3 tools/gameplay/gen/alpine_lab.py --benchmark --grammar spread --seed 41 --level 9107 --out /tmp/alpine-selected
python3 tools/gameplay/gen/alpine_lab.py --benchmark --resume --seed 41 --level 9112 --out /tmp/alpine-selected
```

A targeted level that passes the 3.5-second check also gets the 20-second check. If a prefix run already measured that level, a targeted resume runs just the missing long check and keeps the previous profile, solve and replay when it passes. Measured instability at either duration rejects the layout at filter 4. A load or engine error leaves the validation incomplete. When a later resume retries that ID, it starts again with the short check. `long_settle_passed: true` confirms the long check passed. A false value also covers a requested long check that a short rejection or error prevented from running. Prefix runs retain their original sampling rule (the first of every 20 slots).

The summary counts each measured ID once, including draws and mutation attempts for just those IDs. Targeted resumes retain earlier measurements outside the requested ID. A prefix resume still requires a limit large enough to include all previous results. A stored engine error keeps the aggregate incomplete until its ID is retried.

## Screen for easy wins under random play

Add `--random-play` to an Alpine `--benchmark` run to measure F9 for selected boards that pass F8. The screen uses the exact calibrated fixture in lite mode with its ordinary ammunition and star limits. It starts one fresh world for each of seeds 1–20 in order. For every shot it draws uniformly from the currently eligible bodies, including noncounting props, then independently from five aim offsets on that body. A complete sample passes with at most nine wins and at most one three-star win.

```sh
python3 tools/gameplay/gen/alpine_lab.py --seed 104 --grammar spread \
  --benchmark --random-play --level 9100 --out /tmp/alpine-104-9100-f9
```

The stock `benchmark.json` still reports the F4–F8 results. Check the current case result for an F8 pass before using the separate F9 result in `<case>/random-play.json`. A previous F9 receipt is historical if a newly required long stability check rejects the case at F4. Each attempted sample has its own `random-play-attempt-*` archive. An incomplete sample has no F9 verdict.

Use `--benchmark --random-play --resume` with a matching benchmark fingerprint to validate and reuse complete receipts. Resume retries an incomplete sample in a new attempt from seed 1 using the same 20 seeds. Use a fresh output directory after a source upgrade changes the fingerprint.

Use `--benchmark --random-play-holdout` to request both samples. This flag includes the seeds 1–20 screen. After that sample completes and passes, the benchmark runs a fresh sample on seeds 21–40. Each 20-play sample has its own verdict and must meet the same limits of nine wins and one three-star win. The second sample writes `<case>/random-play-holdout.json` and a `random-play-holdout-attempt-*` archive for each attempt.

A completed threshold failure is recorded as a verdict. The random-play stage exits with an error only when a requested sample is incomplete. With `--resume` and a matching benchmark fingerprint, the runner validates and reuses complete receipts and retries an incomplete sample from the start of its seed range. Interpret a held-out receipt alongside the current F4–F8 and primary F9 results. [Archived seven-shot study with both seed ranges](../../../docs/verification/alpine_109_9105_seven_shot.md)

The screen measures difficulty for this policy, which adapts its aim choices to the live bodies. Player behavior, full-scene difficulty and physical-device play require separate measurements. [Paired random-play evidence](../../../docs/verification/alpine_111_9105_random_play.md)

## Compare a verified lite route with its target window

```sh
python3 tools/verification/solver_depth.py /tmp/alpine-41-full
```

The read-only command prints JSON for the measured levels in one completed benchmark archive. It checks the archived solution, calibrated fixture and native replay log before reporting a route's shot count. A route may fall below, within or above the inclusive target ±1 window. The bounded profile's earliest qualifying shot is reported separately when its calibrated requirement is available. Each profile depth can come from a different sequence, so counts can decrease between depths. When generation metadata names a treatment for the current level, `treatments` reports its options and acceptance flag when provided. Each row retains its terminal gate or native error. Missing proof is counted as unavailable. The output includes fixture hashes for matching repeated inputs across runs. It compares archived evidence. Run an exact replay again after changing an aim file.

On the measured runs for seeds 41 and 104, the selected seed-105 pair, and the three selected pairs for seeds 106–108, the tool found 14 distinct calibrated winners by fixture SHA-256. The verified routes for 41/9107, 41/9112, 104/9102 and 105/9103 fell below their profile windows. This count covers those recorded measurements. [Seed 41](../../../docs/verification/generator_spread.md) · [Seed 104](../../../docs/verification/generator_seed104.md) · [Seed 105](../../../docs/verification/alpine_relocation_105.md)

Add `--stock-profile` to interpret F5 and F6 rejections in the same archive.

```sh
python3 tools/verification/solver_depth.py --stock-profile /tmp/alpine-104-spread
```

For each completed F5 or F6 rejection, `stock_profile` checks the native profile log against the raw fixture and the stored result. It reports counting supply, the profile shot used for calibration, the computed requirement, the first crossing and its position in the target window. An empty profile has a computed requirement of zero and no crossing. For F5 rejections a crossing is descriptive because F5 precedes the depth gate. Missing or conflicting evidence gets `available: false` and a reason. The existing calibrated-fixture and verified-replay fields retain their original meaning. [Calibration archive](../../../docs/verification/generator_goal_limits.md)

When a benchmark captured `PROFILE_WITNESS`, `first_crossing_witness` selects the exact recorded row at the computed crossing. It lists the queued XYZ aim words as big-endian float32, the actual number of shots fired, and the win flag under the profile’s all-target goal. `previous_depth_aim_prefix_matches` compares the preceding depth’s queued aim words with the corresponding prefix of the crossing row. It is `null` at depth one or when the preceding words cannot be verified. A match establishes queued input equality. Compare actual shot counts and replay the fixed route to measure its intermediate states. An invalid optional witness is marked unavailable while the validated profile counts and gate remain available. [Example with distinct depth-one and depth-two witnesses](../../../docs/verification/alpine_123_9106_ground_cap.md)

Use `--authored-threshold` to add `stock_profile.authored_threshold` beside the computed calibration. It checks the raw requirement against the native profile marker and checks effective count and protection flags for every goal. Explicit product selectors are checked against the raw product IDs. If catalog tags or the default ice material can further restrict those products, the raw count is an upper bound on the native supply. For a percentage goal it also verifies the rounded-up requirement. A crossing selects the first archived row at or above the authored threshold and reports that row's count and exact witness when captured. A missing crossing means the available rows did not reach that threshold. For example, the shifted 132/9109 stock profile reached authored 11 at depth three and computed 13 at depth four. F5 and F6 still use the computed quota, and each archived row remains an independently selected profile result. [Shifted 132/9109 profile](../../../docs/verification/alpine_132_9109_percent_deck.md#independent-stock-profile-after-shifting-p13-left)

### Group an archived opening's credits by authored support

Use the exact fixture, its trusted Python chapter recipe, and the single-shot observer and proof JSON used in the 127 and 129 studies. Python executes the recipe file when loading `LEVELS`.

```sh
python3 -B tools/verification/credited_supports.py \
  --fixture /path/to/fixture.json --recipe /path/to/chapter.py \
  --trace /path/to/trace.json --proof /path/to/proof.json
```

The report groups credited products by their original support connections. Groups exclude the table, and each group takes the lowest item ID in its full membership as the label. The report includes the credited products' authored Z coordinates and the first reported product when the observer resolves it. Missing, ambiguous, or unresolved callbacks leave `first_contact` null while the credited groups remain available. The tool checks the fixture and proof hashes, rebuilds the recipe, and verifies the exact binary32 aim, fire event and credits. Conflicting evidence exits with status 2.

On 127 the eleven credits came from one support group. On 129 the same aim and first contact gave six credits across four groups on the original fixture and four across two on the shifted fixture. Support connections describe the starting arrangement. The replay records projectile contacts and scoring. [127 opening](../../../docs/verification/alpine_123_127_f5_openings.md) · [129 comparison](../../../docs/verification/alpine_129_9106_same_aim.md)

## Search full scenery in stages

Prepare a private imported sandbox for the calibrated board. Put its JSON under `tests/gameplay/levels/level_ID.json` inside that sandbox. Keep a separate copy as the reference for the launcher. The command checks that both files match.

```sh
python3 tools/verification/staged_full_solver.py \
  --fixture /tmp/alpine-115/9103/level_9103.json \
  --sandbox /tmp/ssbox/alpine-full \
  --out /tmp/alpine-115-full-search \
  --strategy width-first
```

Both strategies start with beam width 1 and one center aim per product. `width-first` widens the beam to 3, while `offsets-first` adds candidate aim points to reach 5 per product. Both end at beam 3 with five aims if needed. The launcher uses the fixture’s three-star shot limit. By default, it stops at the first independently replayed three-star win.

Add `--target-depth N` to continue the selected strategy until an independently replayed three-star win qualifies. Use a positive integer for `N`. A route qualifies when its exact replay uses `N−1` to `N+1` shots inclusive, counts at most 65% of the fixture's required removals on the opening shot and has no two consecutive shots without an increase in the counted total. Progress starts at zero before shot one, so two leading zero-removal shots fail the rule. The launcher retains verified wins that miss these checks and tries the next scheduled stage. Exhausting the strategy without a qualifying route exits with status 1. A malformed proof or incomplete stage stops the run with status 2. Qualification applies to the recorded route on the supplied fixture. The generator's acceptance gates and the board's minimum winning depth lie outside this check.

Use a new output directory for each run. It stores stage logs, exact solver proofs and a summary with the total number of search simulations across attempted stages. A completed search without a selected route exits with status 1. An invalid input or incomplete native stage exits with status 2. [Measured full-scene solver comparison](../../../docs/verification/alpine_full_solver_matrix.md)

## Search full scenery with prefix checks

Use an ordinary lab fixture (ID 9000 or above) with a fixed table, base ammunition and unprotected pieces. From the repository root with `godot` on `PATH`, import a private sandbox from this checkout. Install the exact fixture bytes at `tests/gameplay/levels/level_ID.json` inside the sandbox and leave the corresponding campaign path and index entry vacant. Reserve the sandbox for the search and use a fresh evidence directory outside the checkout and sandbox.

```sh
work=$(mktemp -d)
name="alpine-prefix-${work##*/}"
tools/sandbox.sh "$name" import
box="/tmp/ssbox/$name"
fixture=docs/verification/alpine_heldout_f6_shadow/120/calibrated.json
cp "$fixture" "$box/tests/gameplay/levels/level_9109.json"
python3 tools/verification/prefix_full_solver.py \
  --fixture "$fixture" --sandbox "$box" --out "$work/result" --target-depth 7
```

This opt-in tool runs one full-scene search at beam width 3 with center aims for eligible products. It checks prefixes while building the beam and independently replays the exact aims of a provisional win. Use a positive `--target-depth N` whose `N±1` window overlaps the authored three-star cap. The replay qualifies when every stored aim fires, the first goal crossing is on the final shot within that window, the opening counts at most 65% of the fixture requirement and the count stays nondecreasing with at most one consecutive stall from a zero start.

The evidence directory stores the fixture, native logs, `search-report.json` and `summary.json`. A provisional route also produces an exact `solution_ID.json` for replay. Read the status in `summary.json` before using that proof. Exit 0 means `verified_win`. Exit 1 means `exhausted` or `nonqualifying`. Exit 2 means invalid input or an incomplete run. The result describes the route found within this search's bounds. [Measured stock and prefix comparison](../../../docs/verification/alpine_120_9109_matched_prefix_transfer.md)

Add `--trace-shortlist` to capture witnesses in the native `search-report.json`. Each depth records the first candidate rejected as an early win in search order, or null if none was recorded. The witness contains the exact aims and prefix counts. Its last count is a prediction from a simulation restored from the parent snapshot. A single witness cannot rule out a matching aim sequence later in the search.

The report also records each exact replay already attempted at that depth, in order, up to five. Each entry gives the exact aims, predicted and exact removal counts when available, and whether the route was kept, rejected, or returned as a provisional win. The trace adds no simulations. The existing independent full-scene replay still verifies the exact aims of a provisional win.

## Resume a benchmark

To continue a partial run, use the same output directory and seed with `--benchmark --resume`. The runner checks the engine version and content fingerprint before reusing completed candidates. It retries engine errors and interrupted candidates. The default per-stage timeout is 1,200 wall-clock seconds. For a heavily shared host, for example:

```sh
nice -n 15 python3 tools/gameplay/gen/alpine_lab.py --seed 41 --out /tmp/alpine-41-full --benchmark --resume --stage-timeout 21600
```

To run two benchmarks concurrently on Linux, give each a different sandbox name
and a separate output directory. For example, run these in separate shells:

```sh
python3 tools/gameplay/gen/alpine_lab.py --benchmark --sandbox worker-a --seed 41 --out /tmp/lab-a
python3 tools/gameplay/gen/alpine_lab.py --benchmark --sandbox worker-b --seed 42 --out /tmp/lab-b
```

Each name selects a persistent import cache for the current user. Omitting
`--sandbox` reuses the default cache. Runs that share a cache wait for its
lock. Concurrent benchmarks with identical or nested output directories fail
before generating or resuming. Outputs may use sibling directories under
`/tmp/ssbox` outside the per-user cache and lock namespaces.

The seed-41 comparison records all 20 terminal outcomes and separates target profile depth from exact three-star route length. [Paired experiment](../../../docs/verification/generator_spread.md)

A controlled seed-2026 experiment traces which ice pieces fall after two exact openings and shows a case where the profile undercounts a known first shot. [First-shot cascades](../../../docs/verification/generator_first_shot.md)
