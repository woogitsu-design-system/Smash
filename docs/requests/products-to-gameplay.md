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
