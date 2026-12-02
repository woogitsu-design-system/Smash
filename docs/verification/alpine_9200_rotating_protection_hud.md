# Level 9200 protected HUD marker during rotation

One native Godot 4.6 headless run at exact landed main `194b344b56aaae80799776e70176f5fcc3452679`, tree `57aac76d361a896d03124bb1f9bd565b936ad90a`, verified that the protected HUD marker followed the surviving right bottle through one unpaused 90° turn after an ordinary miss. The private fixture changed the right bottle to protected and lowered the removal quota from two to one. The observer used the stock 540 × 960 gameplay SubViewport with its HUD enabled.

| Measure | Observed |
| --- | --- |
| Intermediate turn | 29 distinct samples, physics frames 160–188, yaw 0.293°–89.707° |
| Marker motion | x = 362.076 px before firing, 238.501 px on READY, 123.575 logical px of movement |
| Projection match | 0.000 px horizontal error at every sample |
| Vertical marker motion | At most 5.446 px from the expected −80 px offset while turning and 6.706 px across all samples. The stock marker bobs by up to 7 px. |
| Final state | READY at physics frame 190 after one ordinary shot and one turn, zero removals or protected-loss events, one shot remaining |
| Final protected bottle pose | Within 0.00125 mm of the mathematical 90° turn from the measured opening pose |

Intermediate samples passed the rigid-body freeze gate and live marker identity, visibility, on-screen position and projection gates. The evidence records logical HUD coordinates in the stock Linux headless scene. The raw observer log retains the Godot shutdown warning about leaked ObjectDB instances and four resources still in use at process exit. Both processes exited 0, the observer verified that its gameplay and SubViewport instances were freed, all 1,189 scoped stock files were restored and checked, and the host removed the private project and per-stage directories. The shared lock was available and no active Godot or Xvfb process remained on readback.

## Evidence

- `input/` contains the exact executable seal and supporting source. `input/SHA256SUMS` SHA-256 is `26e3d5dff0b1bb6c4bd919e6776a1054404e8314b2e9de05aa76feecb8222c7a`.
- `raw/import/` and `raw/observe/` hold the unchanged per-stage process records and native output. The single raw `PROTECTED_TURN_9200` observation equals the observation in `raw/terminal.json`.
- Run `sha256sum -c SHA256SUMS` and `python3 -B verify_receipts.py` from the extracted directory for a local readback. The latter uses the sealed observation validator on the raw log and verifies stage exits, fixture hashes and retained counters without invoking the engine.

[Sealed trace and raw stage logs](alpine_9200_rotating_protection_hud/receipts.tar.gz) · [Earlier turntable checks](../agents/turntable_lab.md)
