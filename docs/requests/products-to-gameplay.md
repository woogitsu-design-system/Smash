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

## 7. Candy Works products (2026-11-29) — notes for level tooling, nothing blocking
New ids (all tagged `candy`): `gumball_jar`, `lollipop_box`, `choco_stack`, `gummy_tub`, `candy_cane_beam`,
`cupcake_tray`, `macaron_stack`, `toffee_tin`, `marshmallow_block`, `iron_weight`, `jelly_block`, `golden_candy`.
Table and measurements: `docs/agents/products.md` ("Candy Works products").
- **`iron_weight`** (6 kg, `none`, friction 0.6): unbreakable base / anchor. Resting on top of light goods it did not
  dent them in the bench (cookie_pack, cereal_box, marshmallow, cupcake_tray, macaron_stack, lollipop_box, gumball_jar),
  and a weight dropped 0.6 m onto a `cookie_pack` did not dent it either: the reported contact impulse of a body
  stays near its own m·g/60 (weight 0.98 N·s, light goods ≤ 0.16), whatever rests on it. So the weight crushes
  nothing by itself; only the ball or a fall of the light item damages it. It carries the `metal` tag — a
  `remove_tagged: metal` goal would count this unbreakable item as a target (use product ids or `tin`/`can`).
- **`jelly_block`** (`rubber`, bounce 0.55, `none`): Godot adds the bounce of both bodies, so the normal ball (0.25)
  rebounds to ≈ 60 % of its drop height. Expect a larger lite/real gap in the solver.
- **`golden_candy`** (`special`, `none`): bonus target via `remove_tagged` with tag `golden` (or the product id). It
  cannot be destroyed, only knocked off. HUD goal icon falls back to the jar shape tinted gold — a dedicated icon
  would be a ui-lane nicety.
- **`candy_cane_beam`**: material `glass` + `crumble` (crack, then snap; one hit ≥ 6.4 N·s snaps it). It has no
  Damaged mesh, so the first stage shows only the crack VFX, like ice. It is not counted by `break_ice`.
- **`macaron_stack`**: `shatter` at 2.2 N·s (weaker than glass) — counts as removed when it bursts.
- **`marshmallow_block`**: friction 0.9, 0.12 kg, dents at 1.5 N·s; `debris_scene` is null (like the cans).
- **Not built — needs your code:** an explosive snack (catalogue B4: radial push on break, a `burst` block in the
  product entry). Say the word and products will supply the popcorn bucket visual + debris.

## 8. Rooftop Fair products (2026-11-30) — notes for level tooling, one optional code request
New ids (all tagged `fair`, none carries another world tag): `popcorn_bucket`, `cotton_candy_tub`,
`candy_apple_tray`, `soda_cup`, `pretzel_box`, `lemonade_jug`, `plush_box`, `ring_toss_crate`, `tin_can_red`,
`tin_can_teal`, `sandbag`, `fair_plank`. Table and measurements: `docs/agents/products.md` ("Rooftop Fair products").
- **`fair_plank`** (wood, 1.44×0.20×0.40, 1.4 kg, `crumble` 4.5): same footprint as `ice_beam`, so it can replace it
  in any recipe; it grips (friction 0.60 vs 0.12) and is not counted by `break_ice`. First normal-ball hit cracks it
  (Damaged look), the second snaps it; one hit ≥ 7.2 N·s snaps it at once. All supports of one plank must have the
  same height.
- **`tin_can_red` / `tin_can_teal`** (0.2 kg, radius 0.13, height 0.32, `dent` 1.4, no debris): pyramid pitch 0.27 m
  (next row shifted 0.135 m). 3-2-1 and 4-3-2-1 pyramids rest stable; one ball into the bottom row clears a 3-2-1
  pyramid. They carry `metal`, `can` and `tin` tags — a `remove_tagged: metal` goal counts them.
- **`sandbag`** (4 kg, `none`, friction 0.9, bounce 0): low unbreakable anchor / lid. It crushes nothing by resting.
  Do not rest it on ONE tall plastic cylinder (`soda_cup`, `orange_bottle`): it keeps creeping; two cups side by side
  are fine. Material `rubber` floats in WaterService — avoid it in harbor levels near the edge.
- **`ring_toss_crate`** (wood, 2 kg, `crumble` 5.0): behaves like `wood_crate` (crack, then planks), 2 cm taller.
- `plush_box` and `cotton_candy_tub` are very light (0.15 kg) and dent at 1.2 N·s.
- **Optional, needs your code:** explosive popcorn (catalogue B4). `popcorn_bucket` exists with visual, Damaged and
  popcorn debris; it needs a `burst` block in the product entry + `_apply_burst` on destroy. Say the word and products
  adds the data block and a `shatter` variant.
