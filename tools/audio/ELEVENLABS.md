# ElevenLabs audio (current game audio)

All files in `assets/audio/*.ogg` were generated on 2026-11-29 with ElevenLabs through the project's Composio
connection (`ELEVENLABS_GENERATE_SOUND_EFFECTS` model `eleven_text_to_sound_v2`, `ELEVENLABS_COMPOSE_MUSIC`
model `music_v1`, instrumental, `generation_mode: loop`). They replace the earlier numpy-synthesized set
(`tools/audio/synth.py` can still regenerate that fallback set).

Post-processing (`tools/audio/normalize_elevenlabs.py`, run inside the download folder): SFX are trimmed
(leading/trailing silence), peak-normalised to −1.5 dBFS, mono 44.1 kHz OGG q4. Music: loudnorm −18 LUFS,
stereo OGG q4, 60–75 s loops. `impact_cardboard_a` and `impact_rubber_b` are pitch-shifted copies of the
`_b`/`_a` variants (the generations for them came out near-silent).

## Prompts
| id | prompt (abridged) |
|---|---|
| cannon_fire | cartoon toy cannon firing a soft rubber ball, punchy cute pop with small air whoosh |
| cannon_aim_tick | tiny soft plastic ratchet click of a toy mechanism |
| whoosh | quick light whoosh of a small ball flying through the air |
| impact_* | per material: cardboard thud, plastic bonk, glass clink, tinny can clank, ice thunk, wooden crate knock, rubber boing, boardwalk thump (two variants each) |
| break_* | glass jar shattering, ice cracking/crumbling, cardboard rip, wooden crate splintering, plastic bottle crunch + fizz, soda can crush + fizz |
| click/back/pause/error | soft bubbly UI pop / descending swoosh / two-note blip / two soft low boops |
| buy/coin/star | cha-ching with coins / arcade coin ding / sparkly ascending star chime |
| combo/booster_select/burst/boing | rising arpeggio / power-up whoosh / confetti popper / cartoon spring |
| chest_open/daily_reward | chest creak + sparkle + coins / short reward fanfare |
| slowmo/mega_smash | time-slowing swoosh / big cartoon crash of a snack tower with small cheer |
| victory/defeat | level-complete fanfare (brass + xylophone) / gentle cartoon sad trombone |
| music_boardwalk | sunny seaside boardwalk: ukulele, steel drums, marimba, shaker |
| music_harbor | harbour festival, light sea-shanty: accordion, fiddle, guitar, tin whistle |
| music_alpine | alpine village: accordion, glockenspiel, guitar, pizzicato, whistled melody |
| music_menu | cozy menu theme: marimba, soft pads, plucked guitar |
| splash | small object plopping into sea water, short light splash (added 2026-11-29) |
| splash_big | heavier object splashing into sea water, bigger splash with droplets (added 2026-11-29) |
| crack_wood | wooden crate cracking under impact, short dry wood crack, not fully breaking (added 2026-11-29) |
| music_candy_works | (2026-11-30) toy candy factory loop: pizzicato strings, glockenspiel, celesta, marimba, ukulele, claps, ~110 bpm |
| music_rooftop_fair | (2026-11-30) rooftop funfair at golden hour: band-organ flavour, accordion, brushed drums, upright bass, guitar, light brass, ~105 bpm |
