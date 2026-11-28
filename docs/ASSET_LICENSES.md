# Asset licenses

## cannon agent (props, VFX, audio)
- `assets/cannon/meshes/*.obj`, `assets/cannon/materials/*.tres` — original procedural models and palettes generated
  by `tools/cannon/build_props.py` (own code, numpy only). No external assets, no AI-generated images.
- VFX and audio: nothing shipped yet (stubs only), so no assets to license.

## ui agent

| Asset | Path | Source | License |
|---|---|---|---|
| Baloo 2 (variable font, wght 400–800; full Polish glyph set verified with fontTools) | `assets/fonts/Baloo2.ttf` | https://github.com/google/fonts/tree/main/ofl/baloo2 (commit `5026800714d07231937d92eb4cceabf06e05d74e`), upstream https://github.com/EkType/Baloo2 — Copyright 2019 The Baloo 2 Project Authors | SIL Open Font License 1.1 — full text in `assets/fonts/Baloo2-OFL.txt`; font file unmodified |
| UI icons (32 SVG: pause, play, retry, map, gear, lock, music, sfx, vibration, language, hand, check, arrow, wrench, close, palette, exit, fps, star, star_empty, coin, ball, crate, jar, bolt, ammo, gift, chest, chest_open, booster_heavy, booster_burst, booster_bounce) | `assets/ui/icons/*.svg` | Hand-written SVG by the ui agent for this project (no stock packs, no generated images) | Original work, project-owned |

Note: Fredoka (the other candidate from google/fonts) was rejected because its cmap lacks ą ć ę ń ś ź ż.
