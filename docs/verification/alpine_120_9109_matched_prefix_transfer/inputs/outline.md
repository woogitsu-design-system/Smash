# Matched prefix-search transfer on Alpine 120/9109

## Fixed membership

The eligible archive is the two-slot [held-out F6 continuation](../Snack-smash/docs/verification/alpine_heldout_f6_shadow/plan.json). It prospectively chose each seed's lowest level ID with an accepted ordinary spread replacement. Both slots passed both stock F4 endpoints and F5, then crossed their computed goal before `T−1` in the stock lite profile. Both have exact calibrated geometry and an independent ordinary full-scene three-star replay. Exclude 121/9107 because #98 already used it to develop the method. Run the entire remaining set in seed and level order. It contains only 120/9109. Preserve a blocked or incomplete slot without substitution.

| Archived slot | Stock early F6 profile | Archived independent full 1×1 | Transfer status |
| --- | --- | --- | --- |
| 120/9109, q10, T7, cap8 | [4,6,8,11], crossed at 4 | [3,5,8,10], depth 4, 68 search simulations | Sole held-out matched pair |
| 121/9107, q8, T6, cap7 | [4,6,8,9], crossed at 3 | [2,2,2,4,5,8], depth 6, 163 search simulations | Used by #98 |

The historical 120 full 1×1 is context. The same-configuration stock 3×1 has not been measured in this archive. Either new arm can qualify.

## Pair and gates

Use the exact archived **calibrated** 120 fixture in both arms. It has 27 objects, 11 effective targets, q10, 90% remove-percent (Godot computes `ceil(11 × 0.90) = 10`), 15 base shots, an eight-shot three-star cap, no turn, no grants and no protected pieces. Freeze T7 and [6,8] from the historical plan. The raw fixture requests q9 at 75% and serves only as provenance.

Run stock 3×1 first, then prefix-constrained 3×1. Each arm gets one fresh headless Linux/Jolt search process, full scene and HUD off, fixed 60 FPS, base cannon, no extras, zero jitter, seed 1, center aims, at most 150 candidates per parent, stock batch40 and at most five exact rechecks per depth over at most three retained parents, cap8. The control invokes stock `slow_solvability.gd` directly for 9109 with `SOLVE_REAL=1 SOLVE_BEAM=3 SOLVE_OFFSETS=1 SOLVE_EXTRA=0 SOLVE_JITTER=0 SOLVE_SEED=1`. The intervention uses the same search settings and ranks the eligible subset by stock victory, then removal, then score.

Each arm's winning search proof triggers one independent stock `replay_progress.gd` invocation in full mode with the exact ordered float32 aims. It qualifies if all aims fire, three stars are attained, final removal reaches q10 for the first time, depth is 6–8, the first shot removes at most six (65% of 10 is 6.5), and counted removals never decline or stall twice successively starting from zero. Keep provisional counts and independent prefix counts separately. An exhausted arm has no replay. Classify timeout, native failure, malformed proof or skipped arm as incomplete and retain available evidence. Any continuation to the second arm requires successful quiet-state restoration; never rerun either arm or widen.

Report pairs as only prefix qualifies, both qualify, only stock qualifies, neither qualifies, or incomplete. Keep the fixed denominator at one and report operational completion for each arm. The only-prefix outcome is evidence of transfer on this case. Qualification by both arms shows that each method can find a strict route on this fixture. Costs are charged root/candidate/exact search simulations and independently replayed prefixes. Predicted rejections are exclusive first reasons and concern every evaluated snapshot candidate; exact rejections concern only surviving ranks attempted. Scope conclusions to the bounded pair. The archived full 1×1 completed 68 simulations in 15.1 s, while #98 used 278 simulations and reached its report in about 67 s from preflight. The 120 layout has fewer objects than 121 but permits one more depth, so early stock timing cannot forecast constrained search. A 900 s search and 600 s replay limit for each arm gives a 50-minute upper process envelope. Reserve an uninterrupted native window after the separate 9200 testing.

## Preflight pins to carry forward

Use `c9b6a33ae7e914bc146d5567c4a278d21b0441a1` as measured runtime anchor. The current #98 archive checkout `1cc59d42947f24c0b8d8122aee3afd08cfc849d0` is byte-equal on assets, data, i18n, project, scenes, scripts, shaders, support scripts and both stock native entry points. Pin the eventual actual clean revision before launch and verify these paths against the anchor by Git diff. If later changes violate parity, run from the exact anchored runtime with an external copy of the #90 fixture and #98 experiment reference. The runtime anchor and archival source revisions both remain part of the future receipt.

| Exact artifact | SHA-256 |
| --- | --- |
| #90 continuation plan | `e634ec92c8fd338834d6e7de0579751d1deebe97d205c30131c33b5e95b61c93` |
| #90 archive SHA256SUMS | `fc1e182c32e24962a7320c6b76c391bf0035b1083a0514202566f6871284c51f` |
| 120/calibrated.json | `a653763c4a638bb8e1fa112f190ed83b0314223d3f38087a46c92d1a69b3e95b` |
| 120/calibration.json | `322063793907e0bb209054cb72f35dd498e488d98d69e601471e142628798e94` |
| 120/raw.json | `a4db77e5797abb4087f8ba1dd329cc0036cb8310c29cb3402c04982931e1f5a7` |
| 120/stock/result.json | `f8208dbc0cd1471a0e9a914bf6486f92d32f8b17241cc8b1ad1780ce7aabb705` |
| 120/stock/profile.log | `083c14b7475dc1d556216add1894d5da2c81a35faace3762818f0e88ee4860a0` |
| 120 archived full exact 1×1 proof | `26e60dd63e10e4dfa25694d7221ad09628d505bbedce1853aa7a25bcf0e3e9cb` |
| 120 archived full 1×1 replay log | `5eb6d27c1c7dbebeda19554e72d846fa1f6feb0113f4cf1f16393d7b4638903f` |
| 120 archived full 1×1 verification | `3a672b650c1ea0fd0c606428a919c0b0d5ea50d90cde3b59d7e9fc7a07e5eb9e` |
| #98 archive SHA256SUMS | `895fca481e2798ac028a018c85335c430528ba32af1e05460f19a5ad10e37305` |
| #98 exact engine driver | `b072589795b17173588565bee11310a742c6fbb1c6d58904c141282ff68622ab` |
| #98 exact adapter driver | `5aad8237fd6e56719a00d55df9db1dec86d9eb29b873f2d9050cc14115001965` |
| Stock slow_solvability.gd | `2ea93837259aeb90e6361c107efbc5234ef953b0f64afe75e972e2211bef2de4` |
| Stock solver.gd | `dfcf9e898b1b4a4ff4378ef97fadf5988a7425b0e4d79d77810cfbc6e689e582` |
| Stock level_sim.gd | `497aefc5dcb96f252dac55172a26fd8843e5e12c39beafb5be48caac15148037` |
| Stock replay_progress.gd | `782a2a42a06efca929bf21c72ea1bb459a53c8f68ff116b9e7cbbef39fadfdbf` |
| project.godot | `12f9d352e05d5370f2e325e14ba91b6c7563a1b57fb36684a3fc64f91be4a5cb` |
| data/products.json | `3a21a745d3476e0180058c3adbb1db903b6a9e41547979f9d90eab8839a1e94f` |
| data/levels/index.json | `67abbc08da0c414b91268c120ec89ed3761c23dfaeb8ee391b4ff3a8fcf3fefe` |
| Linux Godot 4.6.stable.official.89cea1439 executable | `9995532a9ddb6fc81bb510546fcb5b780175e766096f9be3e58cf403258f4898` |

Before native work, freeze the exact derivative driver, case declaration, launcher and independent checker, and verify clean sources, free disk/quiet engine window, empty fresh run paths and private imported project. Neither campaign index nor `data/levels/` may shadow 9109. Bind installed lab path and SHA before and after each arm, verify the loaded effective goal and target IDs, sanitize inherited mode/solve flags and isolate XDG per process. Install only the planned private fixture and optional experimental scripts, and preserve the restoration receipt.

## Minimal adaptation of the 121 experiment

Leave the #98 sources byte intact. Give the derivative solver and adapter one shared, validated declaration for seed, level, fixture path and SHA, expected world/goal type/effective goal and supply, ordinary ammo, object count, requested depth, and the fixture's three-star cap. Use T−1/T+1 for the route window and retain the authored cap for the common search bound. Do not equate window upper edge to the authored cap even though both equal eight here. Verify the loaded percentage-derived q and exact fixture hash before executing. The adapter reports those same controls from the declaration. Keep the 65% and one-stall policy, physics mode, stock sorting, stock replay, shot-fired checks, batching and tick scheduling unchanged. Freeze the shared case values before reuse and confirm all 121 values still describe the archived control, without rerunning 121.

This outline adds no implementation or native authorization.
