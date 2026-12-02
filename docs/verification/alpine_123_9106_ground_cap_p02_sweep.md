# Seed 123 / 9106 B · bounded p02 relocation sweep

The p02-only sweep found no placement that adds an independent support or screens the measured second-shot lane. Several positions increase p02’s projected overlap with the lintel when imposed on the measured READY pose. The projections describe contact-area geometry in the held pose model.

## Exact B reference

The renewed trace replayed the two exact stock witness aims `be8a3d703f7fffff3f28f5c3` and `be34c2d23f7ff875bdf4b3af`. Shot one reported p25 first and credited p25 and p01. At frame 330, p02 was at `(−0.176524431, 0.999884903, −0.119483344)` m, matching the second aim bit for bit. p02 had moved +28.48 mm X and −159.48 mm Z from its authored pose. The second shot reported p02 first at frame 342. The first sampled p05 threshold was 3.155° tilt at frame 366, 36 frames after launch. Four further credits completed the six-target replay. These are contact, timing and scoring observations. They leave the load-bearing contact sequence unmeasured.

The original stock profile's `[3,6]` depth maxima are separate. Its best isolated opening used a different aim and credited p01, p04 and p25. The two-shot winner began with the renewed trace's p25 aim and its first shot credited only p01 and p25.

## Bounded geometry

The sweep covers 1,257 points on a 5 mm grid within 100 mm planar displacement of authored p02. It keeps all other placements, the exact stock support graph, the count set, the quota and p25’s 37.1 mm deck footprint margin. A 5 mm unintended floor-body clearance screen leaves 119 positions. All 119 also satisfy the stock placement, visibility and F3 novelty checks. The novelties for the maximum-overlap near miss were 0.390, 0.323 and 0.387 against floors 0.365, 0.278 and 0.233.

| Projected p02 top against p05 bottom | B | Near miss with p02 shifted +100 mm Z |
| --- | ---: | ---: |
| Authored opening overlap | 0.160000 m² | 0.120000 m² |
| Held measured-READY overlap | 0.100823 m² | 0.140821 m² |

The held model applies the authored displacement to p02’s observed pose and leaves the rest of the board fixed. The projected footprints disregard vertical separation, actual normal forces and whether a contact supports weight. Fifty-nine positions increase the held overlap. None adds a new supporter, and the p03/p04 geometry remains the same if p02 departs. The maximum is at the sweep boundary. It gives a contact-area tradeoff without establishing greater redundancy or a reason to select a candidate.

## Shot lanes

The literal second aim still sits inside the held p02 cube for any translation in the 100 mm disk. The sampled low arc before the aim point avoids all unchanged modeled bodies. Its closest modeled clearances are 61.3 mm to rear p28 and 77.7 mm to p05. Moved p02 remains the first entry in the near miss. Aiming at the moved p02 center and both flanks still enters p02 first. The p03 center/right, all three p05 aims and the tracked right-column rows remain exposed. The p04 lane still reaches noncounting crate p26 first. The report retains individual alternate rows, including rear p28–p30 and upper p32–p34, as geometric entries only.

The model also keeps p25 as first entry on both authored opening probes. Moving p02 forward advances its later free-flight entry on the renewed opening from 177.50 ms to 170.75 ms. The projectile has already encountered p25 by that point, so the timings identify an interaction opportunity without predicting the real course or matching prefix. The hybrid pose uses every recorded tracked transform at READY and holds other surviving bodies at authored poses. New settled states, impacts, credit masks and stock difficulty remain unmeasured.

## Reproduction

Run `python3 -B verify.py` from a fresh extraction. It authenticates the manifest and regenerates `result.json` byte for byte using Python and the bundled inputs. `--repo /path/to/repository` additionally checks the embedded stock Python and catalog blobs against `fa4aa09d4d235b2117c5f95274aa715723d46b7e`.

- Exact B fixture SHA-256 `fe5e99e5499624dbba5ad5e6bccf75d9bc3f9c210563d9e05d76fc8936949323`. Archive member `inputs/B/level_9106.json`.
- Renewed B observer terminal SHA-256 `6e7ba0f3cf14c026f0f29c7c80a6b2d354f3053bbb3fcd543da2c5b0319822f7`. Archive member `inputs/renewed/terminal.json`.
- Renewed raw pose and events SHA-256 `416b7ece6fe15f20581cc7a1f5c92855ae1fc6d76b1bbe75caf297749d281ce8`. Archive member `inputs/renewed/replay/native.log`.
- Independent B stock profile SHA-256 `a465fe1cd702be5f84e8a324f2efdbf6dd2fc78a8d720e4c4c86312ab494d95c`. Archive member `inputs/stock-profile/native.log`.

[Reproducible sweep archive](alpine_123_9106_ground_cap_p02_sweep/receipts.tar.gz) · [Measured renewed witness](alpine_123_9106_ground_cap_renewed_witness.md)
