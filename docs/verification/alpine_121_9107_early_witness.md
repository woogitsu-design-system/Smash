# Independent replay of a screened Alpine 121/9107 route

The first screened four-shot witness from the shortlist trace won three stars in a fresh stock full-scene replay. All four exact aims fired, and the recorded removals `[2,5,7,8]` matched the prediction at every prefix. The first recorded count to reach the requirement of eight came at shot four, one shot before the five-to-seven-shot window. [Exact witness](alpine_121_9107_early_witness/run/witness_9107.json) · [Native replay](alpine_121_9107_early_witness/run/replay.log)

The plan selected the first `early_win` witness from the trace's depth-four snapshot row before this replay. The row counted 12 predicted `early_win` rejections and zero exact `early_win` rejections. Its exact shortlist attempts used other aim lists. The replay used the archived calibrated board with nine counting targets, a requirement of eight, 14 base shots and a seven-shot three-star cap. The run started one headless Linux/Jolt process with full scenery, HUD off and fixed 60 FPS. Stock replay started fresh scenes for the four prefixes. Godot exited zero and emitted ObjectDB and resource diagnostics at shutdown. Fixture and proof hashes matched before and after the replay. [Frozen method](alpine_121_9107_early_witness/method.md) · [Shortlist trace](alpine_121_9107_early_witness/inputs/105-search-report.json) · [Terminal receipt](alpine_121_9107_early_witness/run/terminal.json)

| Earlier route on the same board | Independent removals | Exact aim positions shared with the witness |
| --- | --- | --- |
| [Stock 3×1](alpine_121_9107_early_witness/inputs/97-stock-proof.json) | `[2,5,7,8]` | 1 |
| [Prefix search](alpine_121_9107_early_witness/inputs/98-prefix-proof.json) | `[2,5,7,7,8]` | 1–3 |
| [Traced prefix search](alpine_121_9107_early_witness/inputs/105-solution_9107.json) | `[2,5,7,7,8]` | 1–3 |

Aim equality compares all three ordered binary32 words at each shot. The witness's fourth aim differs from the fourth aim on both five-shot routes. The test covers one screened aim sequence. It leaves the other screened candidates, contact sequences, body identities and generator acceptance outside the replay evidence. [Frozen comparisons](alpine_121_9107_early_witness/plan.json)

## Reproduction

The measured revision was `82360685664437fa4de3a659f11354b85d70ccd7` with Linux Godot 4.6 stable (`89cea1439`). The archive documents both offline evidence verification and a fresh private-sandbox replay of the exact four aims. [Reproduction and checks](alpine_121_9107_early_witness/README.md)

```sh
python3 -B docs/verification/alpine_121_9107_early_witness/reproduce.py --repo "$PWD" --verify-only
```
