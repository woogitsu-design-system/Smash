# Sundial Scatter's two Burst openings passed their matched controls

The two frozen Burst aims earned credit in different banks. The left aim credited two red jars. The right credited one lime can. Their matched ordinary shots earned zero. Each pair first reported the same sandbag and identical contact coordinates. All four shots resolved READY. The trial ended before any follow-up. [Raw receipts](alpine_9108_sundial_scatter/receipts.tar.gz)

## Fixture and gate

Sundial Scatter is a seven-body Alpine scratch layout at ID 9108. Two low sandbags frame an open center. Three red jars arc toward the left rim and two lime cans occupy the right flank. The goal requires any four of the five counted bodies. The Burst fixture grants Burst on shot one. The ordinary control omits that grant and shares all other authored fields. The source was `ec56f6908f27e8db91ddd49a9ce0fc4738c66b66` and tree `bc829290e2d028700eda8298f91e46787be56ec0`. [Frozen geometry and source](alpine_9108_sundial_scatter/receipts.tar.gz)

| Fixture | SHA-256 |
| --- | --- |
| Burst on shot one | `9486ef2dc7dcda0dbdba9d124310fb1ab61562de59944700489d0f03a69f7212` |
| Ordinary throughout | `b8de48b365fd2ac5dbfa734ac9579140c66ed319e5f5bebc6a10dd12f270d0a6` |

All four stock strict settle stages, 210 and 1,200 ticks on each fixture, passed at **0.00 mm** maximum displacement and **0.00°** tilt with no damage or removals. Each aimed stage then used one exact shot in a separate stock full-scene process, HUD off, at 60 fixed FPS. The observer verified actual ball variant, mass and material, one launch, a settled endpoint, and release of the game and viewport. [Raw stage logs](alpine_9108_sundial_scatter/receipts.tar.gz)

## Opening readback

| Opening | Exact aim words, big-endian float32 x/y/z | First reported contact after launch | Burst credited | Ordinary credited | Selected-bank gain |
| --- | --- | --- | --- | --- | --- |
| Left | `bed1eb853f7a1cac3e2e147b` | Sandbag `p01` at +11 ticks | `p03,p04` | None | +2 |
| Right | `3f11eb853f79db233e99999a` | Sandbag `p02` at +10 ticks | `p06` | None | +1 |

- The left pair reported `(−0.375335, 0.962004, 0.340000)` m. Burst credited `p04` with its destruction flag true at +46 ticks and `p03` with its destruction flag false at +83. It credited no right-side piece. [Left traces](alpine_9108_sundial_scatter/receipts.tar.gz)
- The right pair reported `(0.519909, 0.960371, 0.470000)` m. Burst credited `p06` with its destruction flag false at +63 ticks. It credited no left-side piece. [Right traces](alpine_9108_sundial_scatter/receipts.tar.gz)
- Both pairs met the frozen 20 mm same-aim position gate with exactly 0 mm difference. The contact and credit records show a bounded first-shot contrast. The intervening collision order, complete routes, scoring beyond shot one, manual touch and device play remain unmeasured. [Terminal receipt](alpine_9108_sundial_scatter/receipts.tar.gz)

## Evidence and cleanup

All eight Godot 4.6 stages exited zero. Raw logs retain the engine's shutdown diagnostics. The runner removed the temporary fixture, verified 1,148 scoped stock blobs, and released the private project and transient state. After extracting, run `sha256sum -c SHA256SUMS` and `python3 -B frozen/opening-runner/run.py readback --out evidence/native`. The terminal SHA-256 is `2bb82d6aa48b48ba22a49ee063cdb4e4caefde3f1ec49104c59bd7f684b2b584`. Archive SHA-256 is `f1c7c5a1353b1dca38b321609f440c3c797c55e205efd80f788549d7a13c3658`. [Verified archive](alpine_9108_sundial_scatter/receipts.tar.gz)

Separate full routes reproduced each measured Burst opening and earned three stars with two and three shots. [Both complete routes](alpine_9108_sundial_scatter_completion.md)
