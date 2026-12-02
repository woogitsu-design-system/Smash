# Burst Boundary 9213 · equal credits and different protection outcomes

On this authored Candy Works lab, both second-shot Burst aims credited the same two macarons. The far pad won three stars. The near pad reached 2/2. The protected gumball jar was lost and the level ended in defeat. An ordinary shot at the same near aim hit the same point, preserved the jar and returned READY at 1/2. [Raw stage and observer receipts](candy_9213_burst_boundary/receipts.tar.gz)

All three fresh full scenes started with matching five-body positions and rotations. They fired ordinary aim `bf6000003f8666663e851eb8`, first reported p01 at +11 physics ticks and credited only p01. Their four surviving body poses matched exactly at first READY. The 540×960 HUD showed 1/2, four rounds and the p05 shield in every arm. The two candidate arms showed Burst for the next shot, and the control showed ordinary. The stock ray from the jar’s center projection selected p05 at about (407, 571) px in each arm. [Matched opening and HUD readback](candy_9213_burst_boundary/receipts.tar.gz)

| Second shot | Exact aim as BE XYZ binary32 | First reported contact | Range to p02 / p05 at report | Settled result |
| --- | --- | --- | --- | --- |
| Far Burst | `bf0000003f866666be4ccccd` | p03 at +13 ticks | 0.715919 / 1.360447 m | 2/2, jar intact, 3★ victory |
| Near Burst | `3e99999a3f866666be3851ec` | p04 at +12 ticks | 0.750175 / 0.626815 m | 2/2, protected jar lost, defeat |
| Near ordinary | `3e99999a3f866666be3851ec` | p04 at +12 ticks | 0.750175 / 0.626815 m | 1/2, jar intact, READY |

Both near shots reported [0.280952454, 1.032150984, −0.060000181] m with 0.000 mm pairwise discrepancy. The near Burst credited p02 on frame 325, reported p05 protected loss on frame 330, then entered DEFEAT on frame 443. The far Burst credited p02 on frame 122 and entered VICTORY on frame 204. Both p02 credits reported `destroyed=false`. The far Burst and the ordinary control left the jar undamaged in its first READY pose. All arms finished the second shot with three rounds.

Stock Burst has a 1.15 m radius. Distances use the centers sampled at the first-contact report after stock Burst handling. The test addresses protection and credits for these fixed shots.

The hand-authored fixture has no generator seed and uses private, unindexed lab ID 9213. Its SHA-256 is `825fde8115620368d0820e8ff1a21627e908cde81690f0225f5ca34aaf1935d9`. The ordinary control removes only the shot-two grant and has SHA-256 `ec77c144d744f6ba38745dda6db68d0e6568c8a7f3785a01ec13268941271291`. The one stock import, both strict windows and one three-arm observer exited zero on `34bbd407b1cac9298508815f25b6ca4bb081cc90`, tree `a036971b7311e92a0a3455efd9ad8fd98b85cd40`, using stock Godot 4.6 stable and fixed 60 FPS for scripted stages. At both 210 and 1,200 ticks, five bodies reached READY with 0.00 mm maximum displacement, 0.00° tilt, no damage and no removals. All three scenes released, the exact candidate was restored before observer exit, and the launcher removed the private overlay and reverified all 1,189 pinned paths. The raw observer retained `WARNING: ObjectDB instances leaked at exit (run with --verbose for details).` and `ERROR: 22 resources still in use at exit (run with --verbose for details).` [Unchanged process receipts](candy_9213_burst_boundary/receipts.tar.gz)

Verify archive SHA-256 `7cf1f2591125ebfa7aefcf63e6f14c9d849b5e1c12e7e593865473834cab3f4f`, then follow its `REPORT.md` for offline readback. The terminal SHA-256 is `6206dcb033ca747bb4ada390ff51829f99e33c92e981248f5a2b8c925bf81f0e`. [Portable archive](candy_9213_burst_boundary/receipts.tar.gz)
