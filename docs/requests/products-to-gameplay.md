# products → gameplay

1. **Debris reparenting warning (cosmetic, debug builds only).** `scripts/gameplay/destruction_service.gd::_activate`
   re-parents pieces of an instanced debris scene; instanced children keep `owner = <scene root>`, so Godot prints
   `Adding 'Shard4' as child to 'Debris20' will make owner 'ColaGlassDebris' inconsistent` for every piece (24 lines
   per shatter in `tests/integration/test_playable.gd`). Fix on your side: set `mi.owner = null` right after
   `mi.get_parent().remove_child(mi)` in `_spawn_debris`. Nothing is broken; it is only log noise.
2. **Dent spill.** Debris scenes of `dent` products are authored as "what spills out" (chips + lid, cookies + wrapper
   scrap, cereal rings, crackers, splashes). You already spawn `MAX_SPILL_PIECES` of them on the first dent — good.
   The first children are ordered most-recognisable-first (Lid/Cookie/…); crumbs come last.
3. **Cans** (`soda_blue`, `soda_lime`, `apple_can`) have `debris_scene: null` on purpose (they only dent).
4. Debris pieces are positioned in the product's local space and every piece mesh is centred on its node
   (AABB centre ≈ origin), all ≤ 288 tris, all on the shared product material (1 draw call each).
5. Desktop/lavapipe prints `Image format ETC2_RGB8 not supported by hardware, converting to RGBA8` once per atlas —
   expected (the atlases are stored ETC2 for phones via `PortableCompressedTexture2D`); harmless.

## 6. IMPORTANT — `max_contacts_reported = 8` hides most ball hits on stacked boxes (2026-11, crates breakable)
`scripts/gameplay/product_body.gd::setup` sets `max_contacts_reported = 8`. A box resting on something with another
box on top already has 4 + 4 manifold points, so the projectile's contact is **dropped** and `_integrate_forces`
never sees the hit (no dent / break / impact sound). Measured with `tools/products/measure_crate_impulse.gd`:
- bench, ball 0.45 kg @ 15 m/s on a `wood_crate` with a 4 kg box on top: reported impulse **0.00 N·s** at 8 contacts,
  **7.24 N·s** at 24 contacts (heavy ball: 0.00 vs 14.24);
- in the real levels (332 shots aimed at crates, all 60 levels): registered direct normal-ball hits on
  `wood_crate` **6 → 66**, `wood_crate_long` 10 → 31, `wood_crate_small` **1 → 20** when the cap is raised to 24
  (`SS_MCR=24`). I.e. ~90 % of direct hits on loaded crates do nothing today, whatever `break_impulse` is.
**Request:** raise it to ~24 (`max_contacts_reported = 24`) in `ProductBody.setup`. This also affects cardboard boxes
and ice blocks in stacks. The crate thresholds in `data/products.json` (4.5 / 5.0 / 6.0) were chosen from the
24-contact distribution; resting impulses stay ≤ 0.6 N·s so stability is not affected by the cap.
