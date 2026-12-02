# Spread seeds 141–149 · center ray and finite-ball access

Stock Spread's newer per-slot report preserves first rejection categories and separates the midpoint pass. It does not record whether an independently visible target has a clear cannon path. Seed 136 showed that newly counted rear caps dominate a sizable subset of F2 failures, and either of two countability changes preserved an early native F6 crossing. In measured seed 140 a low-right base remained clearly visible in five rays while the ball reported the scoring apron first and settled with zero credits. The new offline measurement checks whether that optical/ballistic distinction also appears elsewhere in generation, before any native test.

The exact stock source was `48687089a7f895e2fb26b3007a647e3bf8b50a71`. Across the deterministic seeds 141–149 there were 33,696 base draws, including 25,618 F1, 4,925 F2 and 2,973 F3 rejections, and 180 final boards. The 2,670 initial Spread proposals were 628 F1, 1,369 F2, 148 target supply, 282 grounding, 192 novelty and 51 accepted. The separate five midpoint proposals were two novelty rejections and three acceptances. `summary.json` retains the per-seed dispositions. `seeds/*/generation.json` retains the exact per-slot stock accounting and each final board is included. This analysis never changes those outcomes or selects a replacement.

The screen tests one point per effectively eligible target on every final board. It uses the authored center in the nominal Full camera at center and ±4 px cardinals, upright product collider catalog dimensions, and the same aim encoded at binary32 precision for an analytical stock Normal low arc. Recomputing the rays from the decoded binary32 aims gave identical five-ray results across the cohort. World clearance covers the nominal tabletop and floor. Both continuous ballistic motion and gravity-first 60 Hz linear chords sample sphere overlap every 1 ms. A stable earlier label requires both models to agree on the same unique blocker at least 8 ms ahead of the modeled target entry. Disagreement and near ties stay ambiguous. No board in this cohort required the unmodeled rotated-body category.

| Fixed-center result | Count |
| --- | ---: |
| Eligible centers | 1,793 |
| One or more nominal optical rays missed the named target | 139 |
| Five nominal rays first on the named target | 1,654 |
| Both ball models first overlapped the named target, among five-ray passes | 1,359 |
| Both ball models had the same other product at least 8 ms earlier | 227 |
| Both ball models had tabletop/floor at least 8 ms earlier | 25 |
| Ambiguous ball ordering | 43 |

The earlier-product group spans 119 boards, and 113 of its 227 centers had a stock projected visibility fraction of at least 70%. Among five-ray passes, earlier product or tabletop/floor entries occurred at 155 of 512 grounded targets and 97 of 1,142 raised targets. These counts describe the selected design population and its exact center aims. The groups differ in layout, height and scoring. One deterministic example is 141/9100/p01 at `bf0c49ba3f846a7fbdcccccd`, with visibility 88.60%, five rays on p01, and p07 at 162 ms before p01 at 193 ms in both sampled models.

The offline control reproduced the previously measured 140/9104 named firsts for p01, p02 and p04, including the p11 intercept for the p02 aim. It used the corresponding static poses and found first-overlap estimates of 193, 145 and 200 ms. The current cohort has no live settled-pose, collision, credit, profile, F5/F6, usability or difficulty measurements. The result supports recording independent nominal approach data for downstream selection, while keeping stock F2 visibility and actual stock eligibility outcomes intact.

## Offline reproduction

The archive contains the pinned stock source subset, exact generated recipes and fixtures, per-seed stock accounting, all target rows, and the analysis. Run `sha256sum -c SHA256SUMS` after extraction. `python3 -B audit.py` regenerates `summary.json` and `targets.jsonl` in place. To regenerate a stock seed with the same source, run `python3 -B source/tools/gameplay/gen/alpine_lab.py --seed 141 --grammar spread --out <new-unused-directory>` and compare its output with `seeds/141`. No native process is used by either command.

The [static evidence archive](spread_141_149_access/static-receipts.tar.gz) has SHA-256 `f8d0c60ba42eab2a82a8cffa54d50b527b3274e382eed5b797e1e7a032651f9c`.


## Opt-in report and measured control

Run `python3 tools/gameplay/gen/access_report.py /path/to/generated --level 9103` on an existing generator output directory. The report writes JSON to stdout and records modeled ray names and first finite-ball overlaps. Both the V0 seed 41 and Spread seed 143 produced identical fixtures, recipes and metadata before and after the patch. Running the report left all 44 files byte-identical. [Regression receipts and reproducer](spread_141_149_access/access-report-regression-receipts.tar.gz)

On seed 143/9103, the obstructed aim reported the foreground bottle first and eventually credited two items. The direct aim reported its jar first and credited one. The diagnostic records approach geometry. Those credit outcomes come from the separate Full run. [Measured comparison](alpine_seed_143.md)
