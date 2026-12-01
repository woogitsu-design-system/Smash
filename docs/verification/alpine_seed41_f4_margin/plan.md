# Seed 41 F4 endpoint margin readback

**Retrospective, offline only. No threshold adoption.** Ask how many already measured seed-41 layouts would clear the observed short F4 endpoint if the strict 3D displacement limit were 11.00 mm instead of 10.00 mm. Keep the existing horizontal and vertical limits of 20 mm, tilt limit of 2°, zero removed or missing and damaged items, and READY. Use the same stock endpoints. This is separate from the existing endpoint-versus-peak comparison, which held the threshold at 10 mm.

Use all 20 IDs 9100–9119 from each completed chapter, v0 and spread, for 40 fixed measured slots. Also report 27 distinct fixtures after deduplicating by `(seed, level, raw fixture SHA-256)`. Thirteen unchanged layouts share exact fixture bytes across arms. Keep each slot in the per-grammar totals and count each exact shared fixture once in the distinct total. Exclude all other seeds and later perturbed layouts.

## Sources and readback

- V0 raw fixtures and stock short logs are under `measure/seed41/` relative to `/workspace/work`. Its `generation.json` SHA-256 is `df6b82e9a867e55c709b35761558a31f02d2227dff4913b502559ba7a4d34bce`.
- Spread raw fixtures and stock short logs are under `paired-41/`. Its `generation.json` SHA-256 is `68b8cdcb2861c9950a30fad3729bd3b658f7994923fca1b02daec4eb7b7c7462`.
- `slots.tsv` binds each slot's exact raw generated fixture and strict 210-signal stock log and records the printed gate fields. Godot 4.6 `89cea1439`, fixed 60 fps, lite, no shots. Read the original stock verdict and log summary before calculating the alternative. The archived short logs record native verdicts and failure totals. No separate process-exit receipt is assumed for them.
- For the two would-clear fixtures and the remaining miss, cross-check the already archived 1,200-signal measurements in `Snack-smash/docs/verification/alpine_late_settle/ledger.json`, SHA-256 `9cf70c33c32aa2527167db8a2e873c2405e167d1d706381585a48cb5fe7f9eae`. Compare exact fixture digests as well as endpoint values. Keep those long observations contextual because the two full chapters provide the fixed short-endpoint denominator.

Use reported precision. A threshold equality or rounded non-3D guard boundary would be marked unresolved for any row whose counterfactual depended on unprinted precision. No row in this inventory lies on a recorded boundary. Check the original 10.00 mm classifications and agreement among exact shared controls before reporting the 11.00 mm arithmetic.

| Fixed cohort | Stock 10.00 mm | Hypothetical 11.00 mm |
| --- | ---: | ---: |
| v0 slots | 17/20 | 19/20 |
| Spread slots | 17/20 | 19/20 |
| Distinct fixtures | 24/27 | 26/27 |

9102 and 9105 are the same raw fixtures in both chapters and are the only eligibility changes. Their short and long readings are 10.09 and 10.36 mm respectively, with other observed checks satisfied. 9118 remains above the hypothetical limit at 11.93 mm. No native run, generator policy change, or projection of F5–F8 yield follows from this arithmetic. The newly eligible original fixtures lack a stock downstream result under this counterfactual.
