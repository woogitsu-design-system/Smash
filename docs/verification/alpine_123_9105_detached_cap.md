# Grounding the center cap kept one more target on the table

The exact seed 123/9105 two-shot witness counted [5,9] on E and [5,8] on F. Both fixed replays credited the same five pieces on shot one and reported the same first product on each shot. The only difference in final counted membership was the blue can p08. Moving it from the center mast to the tabletop kept it out of the gone mask on F.

F changes just p08, from (+0.220, 2.2745, +0.040) to (+0.800, 1.0345, +0.460) m. It removes the authored p08-on-p05 support edge and keeps all other placements, counted IDs, authored 8/10 goal, ammo and stars. F fixture SHA-256 is 229df6d8c8ce1bdc530b2217f9063071950dddbcf873c13a14816d0bb6873b0a. F passed stock strict settle at 210 and 1,200 ticks, both at 1.76 mm maximum displacement and 0.05° tilt, with zero damage or removals and READY. Exact main a91689550c82dc328067a5d3e74663abe9dabf15 has the same 1,148 scoped source blobs as the earlier E stock profile.

| Shot | Exact little-endian float32 X/Y/Z | First reported product on E and F | E newly credited | F newly credited |
| --- | --- | --- | --- | --- |
| 1 | 02ad1ebf11c7cc3fe67f2bbf | p09 ice cube | p01, p04, p06, p07, p09 | p01, p04, p06, p07, p09 |
| 2 | 0e8d79bc9899893f2a1430bf | p21 ice cube | p02, p03, p05, p08 | p02, p03, p05 |

The fresh E reference verified the previous stock profile's exact first two credit sets. E left p10 as its only counted survivor. F retained p08 and p10. The removal of p04 on shot one was marked destruction in both trials. All other credits were marked removal without destruction. The second shot also reported contacts with p02 and p12 in both trials and p17 in E only. The observer reports first-product identity, contact lists and credit events. It does not establish intervening collisions or per-shot timing.

Both worlds fired two normal shots under the stock lite all-ten, six-round diagnostic and ended READY with four rounds. The measured contrast applies to the exact two aims. No stock search or F6 profile ran on F in this phase. E's earlier stock [5,9,9,10] remains its separate F6 rejection. [E stock profile](alpine_123_9105_center_spacing_profile.md)

All four stages exited zero on Godot 4.6.stable.official.89cea1439, Jolt and fixed 60 FPS. The one private import held at most one direct overlay at a time. Native logs preserved the engine resource diagnostics, and the launcher removed the overlays, project and transient stage state. It verified the 1,148 source blobs again after removing the fixtures. The terminal SHA-256 is bf549659bc9745e9f3b2e15b1a1e9b1bebeb44ad7c3467b69cb65cac3b522f0a.

After unpacking receipts.tar.gz, verify RECEIPT_SHA256SUMS. Extract F-freeze.tar.gz into a freeze directory beside evidence. Verify SHA256SUMS within freeze and run python -B verify_receipts.py "$REPO" from the outer extraction.

A subsequent stock search on exact F reached quota nine on shot three and still failed F6. Its second aim differed from the fixed replay above. [Separate stock search and exact witnesses](alpine_123_9105_detached_cap_profile.md)
