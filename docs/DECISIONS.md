# Owner decisions (newest first)

## 2026-11-29 — after the first phone test of the APK
- **Wooden crates break in 2 hits**: first normal-ball hit cracks (`Damaged` look), second breaks into planks;
  a heavy ball or a fall from high up breaks at once. Settling never damages.
- **Sea**: products that fall into the water splash; cardboard/plastic/wood/ice float and bob, glass/metal sink;
  removed after ~3–4 s. No invisible floor over the water.
- **Sounds** are made with **ElevenLabs via Composio** (prompts logged in `tools/audio/ELEVENLABS.md`).
- **Levels after breakable crates**: re-solve all levels, set new 3★ thresholds from the solver, and **rebuild levels that
  became trivial** (1–2 shots) to keep the difficulty curve.
- **Autonomous work (PR → green CI → merge without asking)** approved for: Compatibility renderer tuning + automatic
  OpenGL fallback on old phones; less brown harbor towers (21–40, re-verified); cannon ≤10k tris + no table overlap;
  alpine street lamp (level 42); background motion (train, boats, lanterns) + break-VFX review.
- **Then: research and create more levels, target 1000 for now — must not be monotonous** (new mechanics, layouts,
  goals, worlds; every level stability-tested and proven 3★-solvable).
- **Usage limits**: stop starting agents above ~75 %, wrap up at ~87 %; the lead may schedule its own resume after the
  5-hour window resets. Watch the weekly limit too.
- **APK**: build/send only when the owner asks (not automatically in the morning).
- Questions to the owner: as clickable choices.
- **All agents run on Fable** (effort medium), max 2 at a time.
