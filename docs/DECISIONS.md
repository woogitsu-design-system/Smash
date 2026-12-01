# Owner decisions (newest first)

## 2026-12-01 — Campaign variety

The owner asked for levels that stay interesting across the campaign. Vary the decisions a player makes between shots. Compare each new board with its neighbors through the starting silhouette, the actual goals and mechanics, and the opening and follow-up shots of a recorded route. Use the existing structural comparison alongside full-scene replays and mobile-renderer captures. [Campaign plan](research/levels_1000.md#44-novelty-and-diversity)

## 2026-11-30 — Rooftop Fair device test

The owner skipped the planned physical Android playtest of Candy Works and Rooftop Fair. Continue laboratory verification. Touch feel, device performance and pause/resume on that build have no physical-device measurements. The physics-freeze decision remains open.

## 2026-11-30 — Codex sessions

- The owner selected Astra for parallel workers and explicitly requested the maximum number of agents for independent development work. This supersedes the earlier Fable/two-worker preference for Codex sessions.
- Publish the current project work to GitHub and leave a handover and a copyable start prompt for the next Codex session. See `docs/HANDOVER.md` §0 and `docs/CODEX_START.md`.

## 2026-11-29 (evening) — levels 61–1000 (plan: docs/research/levels_1000.md)
- **Worlds 61–100: new worlds right away** — Candy Works 61–80, Rooftop Fair 81–100 (as in the GDD), not variants.
- **Special balls granted by levels**: yes, a fixed free sequence defined by the level (e.g. heavy ball as shot 3).
- **Moving table**: turns by a fixed angle **between shots** only (no continuous motion).
- **Physics freeze** after the owner's next phone test; later novelty only via new products/mechanics.
- Other open questions in the plan: use its recommended options unless the owner says otherwise.
- Lead decision (autonomous, "no table overlap"): cannon pitch pivot lowered 0.985 → 0.735; all 60 levels re-solved.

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
