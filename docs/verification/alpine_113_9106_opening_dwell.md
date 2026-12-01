# Completion and batch-return reads on Alpine 113/9106

Across 102 generated aims on the ordinary Alpine 113/9106 fixture, every removal count matched between scheduler completion and batch return. The maximum was five at both reads, above the historical F5 opening limit of three. [Raw probe](alpine_113_9106_opening_dwell/run/probe.log) · [Terminal receipt](alpine_113_9106_opening_dwell/run/terminal.json)

## Fixed measurement

The study used the exact ordinary fixture from the earlier finite opening sweep. That sweep returned a maximum of five removals across 102 generated aims, with one maximizing aim. The older stock removal profile recorded four on its opening. The historical F5 requirement was six, with an opening limit of three. These are separate historical observations. [Earlier opening sweep](alpine_113_9106_opening_sweep.md) · [Frozen method](alpine_113_9106_opening_dwell/method.md)

The observer generated the stock aim list from the ordinary fixture's no-shot lite snapshot. Each candidate fired once in its own new lite world, in one headless process with batches of up to 40. The probe used the six-shot profile ammo budget and an override that resolves to all seven counted ice targets. The observer read each candidate's count when the stock scheduler first marked it done and again at the existing stock read after its batch returned. These are two reads of the same firing. The world stays live until teardown, so candidates that finish earlier can accrue further physics steps. The reads add no scheduled frames. [Frozen method](alpine_113_9106_opening_dwell/method.md) · [Observer source](alpine_113_9106_opening_dwell/run/observer/probe_first_shot_dwell.gd)

## Paired observations

The three batches contained 40, 40 and 22 candidates. Each candidate fired exactly once and was READY at both sampled boundaries. Of the 102 candidates, 98 had a positive interval between reads, spanning one to 330 scheduler steps. The other four were read at zero separation. These boundaries leave the timing of individual removals unresolved. The native process exited zero and logged a Jolt job-limit warning. The fixture and observer hashes matched before and after the probe, and the launcher verified sandbox and user-data restoration. [Raw probe](alpine_113_9106_opening_dwell/run/probe.log) · [Terminal receipt](alpine_113_9106_opening_dwell/run/terminal.json)

## Archived aggregate comparison

The batch-return result matches the earlier sweep's generated count, maximum, single maximum tie count and first maximizing aim in all three binary32 words. In the new sweep that aim was ordinal 92 in batch three, with five removals at both reads and 85 scheduler steps between them (tick/frame `309/1123` → `394/1208`). The earlier archive retains only its aggregate, so its ordered candidate list and first maximizing ordinal are unavailable. The older stock opener of four came from the removal profile’s bounded exact shortlist. Its difference from these two sweeps remains unexplained. [Frozen comparison](alpine_113_9106_opening_dwell/plan.json) · [Earlier opening sweep](alpine_113_9106_opening_sweep.md)

A later first-depth profile observation generated the same 102 aims in the same order. It ranked the five-removal aim ninth and filled its beam after replaying ranks one and two. The replay maximum was four. [First-depth profile observation](alpine_113_9106_first_depth.md)

## Reproduction

The measured revision was `1f5225dc4ff6be636fe1f33dfca4d4114e0b7fcc`. The pinned runtime was Linux/Jolt and Godot 4.6 stable (`89cea1439`) at fixed 60 FPS. The archive documents offline verification and a fresh private-sandbox reproduction of the single sweep. [Reproduction and checks](alpine_113_9106_opening_dwell/README.md)

```sh
python3 -B docs/verification/alpine_113_9106_opening_dwell/verify.py --repo "$PWD"
```
