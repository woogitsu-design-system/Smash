# Rim Index 9114 · the preturn aim addressed a different tin

The same opening shot credited red tin p01 in two stock full Rooftop Fair scenes. Both reached READY at frame 110 with four ordinary rounds, HUD 1/3 and a signed +45° turn. All three live tin positions matched exactly between arms, including the recheck immediately before the second shots. Red p02 was at (0.494975, 0.960000, −0.692965) m, red p03 at (0.813173, 0.960000, 0.219203) m and teal p04 at (−0.537401, 0.960000, 0.565685) m. [Raw signed angles, positions and events](rooftop_9114_rim_index/receipts.tar.gz)

| Arm and shot | Fixed aim, BE binary32 XYZ | Stock ray and first reported contact | Cumulative credits | End angle and state |
| --- | --- | --- | --- | --- |
| Both openings | `bef5c28f3f75c28fbf2e147b` | p01, +14 ticks | p01 | +45°, READY |
| Live A, current p02 center | `3efd6d543f75c28fbf316622` | p02, +15 ticks | p01, p02 | +90°, READY |
| Stale A, p02’s original center | `3f570a3d3f75c28fbe0f5c29` | p03, +11 ticks | p01, p03 | +90°, READY |
| Live B, current p03 center | `3f3ae1483f75c28fbed70a3d` | p03, +15 ticks | p01, p02, p03 | +90°, VICTORY |

At the live arm’s second READY, p03 was at (0.730000, 0.960000, −0.420000) m. The third shot earned three stars with two rounds left and teal p04 live and uncredited. The stale arm stopped after its second shot with HUD 2/3, three rounds and p02 live and uncredited. Both opening routes had two credits after two shots, assigned to different tins. All credit events reported `destroyed=false`. The table records the first reported contact and the credited IDs. The measurements end at the listed states in the headless viewport. [Sealed native traces](rooftop_9114_rim_index/receipts.tar.gz)

The exact hand-authored fixture SHA-256 is `ef177293e4710d326cc5a10cfd292596fbe235a40c897570cd67c57d5d08a7ef`. This is a private Rooftop Fair overlay at lab ID 9114 with hand-authored positions. The older Alpine Quarter-turn Customs archive uses 9114 for a different fixture. [Quarter-turn Customs](alpine_9114_quarter_turn_customs.md)

Both stock strict stability windows, 210 and 1,200 ticks, ended READY with four objects, 0.00 mm maximum displacement, 0.00° tilt, no damage and no removals. The single import, both strict windows and the single two-arm observer each exited zero on `47c3ee7ba426c5be45d53cfe1c9095c6414cf81b`, tree `8018d428ae7af9c0d6c48f0f52eb87c947d07496`, with stock Godot 4.6 stable and fixed 60 FPS for scripted stages. All 1,189 scoped stock files were verified before and after the probe. The private fixture and project were removed and both full scenes freed. The observer log retained `WARNING: ObjectDB instances leaked at exit (run with --verbose for details).` and `ERROR: 12 resources still in use at exit (run with --verbose for details).` [Unchanged process receipts and shutdown log](rooftop_9114_rim_index/receipts.tar.gz)

Verify archive SHA-256 `746f0618f8d9fdb5f7f737e0b45281d778c44f47200d49a0f36f56823b87d6a0`, then follow its `REPORT.md` for offline readback. The terminal SHA-256 is `1d613bfd323a9c1ade59e3f78fb498099684fb32cd053e80c74a87630df2ea51`. [Portable archive](rooftop_9114_rim_index/receipts.tar.gz)

## The stale route also won three stars

A separate fresh full-scene replay reproduced the stale prefix. The same two ordinary aims first reported p01 and p03 and reached the archived +45° and +90° READY states, with only p01 and p03 credited. The live red p02 and teal p04 poses matched the archived second READY. The red diagnostic camera ray selected p02 before the third shot. [Stale continuation receipts](rooftop_9114_rim_index/stale-finish-receipts.tar.gz)

The one fixed third aim was `bec28f5c3f75c28fbf570a3d` (−0.38, 0.96, −0.84) m. It first reported teal p04 at +10 physics ticks at (−0.1096989214, 0.9647960067, 0.7711584568) m. This failed the preregistered first-contact condition, which expected red p02. The terminal retained `measured_gate_outcome` at `third_contact_gate`. [Raw first-contact marker](rooftop_9114_rim_index/stale-finish-receipts.tar.gz)

Stock scoring still credited only p02 on frame 241 and entered VICTORY on frame 257 with 3/3, three stars, two rounds left and the ring still at +90°. Teal p04 remained live, undamaged and uncredited, with the exact same position and quaternion as before shot three. The two fixed routes therefore both earned three stars with teal spared. The first-contact and credit callbacks leave the intervening collision sequence and force contributions unmeasured.

One stock import and one fixed full-HUD replay exited zero at the same pinned fixture, source and engine. Both prior strict stability passes were authenticated. The observer log retained `WARNING: ObjectDB instances leaked at exit (run with --verbose for details).` and `ERROR: 12 resources still in use at exit (run with --verbose for details).` The scene and private project were released, the lab overlay was removed, and all 1,189 pinned paths were verified before and after the replay.

Verify the continuation archive SHA-256 `72d0a2b9b6f5a908ad94209d925105b83ecbab71eb42e089d97be025efce3bb7`, then use its `REPORT.md` for offline readback. The continuation terminal SHA-256 is `4676af76a74a542f0c459be4bc04fc9c5a4c7c1b317c953ff1226032d217a946`. The original paired run and the continuation have separate portable archives. [Continuation archive](rooftop_9114_rim_index/stale-finish-receipts.tar.gz)
