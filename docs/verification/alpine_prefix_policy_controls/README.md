# Alpine prefix policy control-preservation cohort

This evidence supports the [study report](../alpine_prefix_policy_controls.md). The frozen order is 110/9111 ON then OFF, followed by 111/9105 OFF then ON. The layouts were selection negatives in the earlier short-route cohort. This study counts them as two separate fixture pairs. Both modes use the same search driver and the same independent stock replay qualification criteria.

- The [prospective method](inputs/method.md) and [plan](inputs/plan.json) preserve the scientific freeze. The [input map](inputs/reference-map.json) lists all 46 references, each resolved directly to the pinned #102 Git revision. It covers the calibrated fixture and historical 3×1 evidence for both selected slots and the earlier cohort records.
- The [launch manifest](launch/launcher.sha256) and [launch map](launch/reference-map.json) preserve the eight original launch inputs. Five common host and native files resolve to their unchanged bytes in the earlier Git archive. The new launcher, checker and scientific freeze are included here.
- [Preflight](run/preflight.json), [terminal](run/terminal.json), exact fixtures, raw logs, reports, proofs and replay receipts preserve the measured files. [Independent readback](audit.stdout.json) reconstructs the pair outcomes, route qualification and simulation accounting.
- The [ledger](ledger.json) records source identities and evidence totals. From this directory, `sha256sum -c SHA256SUMS` verifies the [archive bytes](SHA256SUMS). See [REPRODUCE.md](REPRODUCE.md) for portable verification and replay.
