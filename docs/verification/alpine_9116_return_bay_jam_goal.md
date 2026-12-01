# A jam-only goal separates the fixed Return Bay routes

On the same three aims, the third-shot bounce arm won the two-jar goal with `[1,1,2]` and three stars. The ordinary arm ended READY at `[1,1,1]`, one jar short with seven rounds left. Both arms reported third-shot contact with the red jar `p02`. Only the bounce arm credited it. [Original seven-removal comparison](alpine_9116_return_bay.md)

## Goal-only change and matched opening

Each 9116 fixture changes only its goal from seven counted removals to `remove_tagged` with `tags: ["jam"]` and quota two. The exact layouts, products, original target flags, shot schedules, ten base rounds, five- and eight-shot star limits and nine binary32 aim coordinates were preserved. The stock loader filters the target roster to the orange jar `p06` and red jar `p02`. The stock HUD selects a gold jar icon with an initial `0/2` counter for this data. The measured comparison used the full scene with the HUD disabled, so that cue was checked in source.

The original strict stability receipts cover the unchanged geometry. Two fresh two-shot runs verified the same READY counts, gone masks and bank poses on the new goal. The first shot credited orange jar `p06` in both arms. Shot two added no credit. Red jar `p02` and the screen remained in place at READY. Each fresh three-shot run reproduced its own opening observations before the final aim.

| Full-scene arm, HUD off | Counted prefixes | Shot-three credit | Shot-three launch to final transition | Final result |
| --- | --- | --- | ---: | --- |
| Third-shot bounce | `[1,1,2]` | `p02`, red jar | 123 physics frames | VICTORY, three stars |
| Ordinary | `[1,1,1]` | None. Blue soda `p03` was gone outside the jam goal. | 111 physics frames | READY, one of two |

Both third shots first reported the angled iron screen `p01` at the same callback point. Bounce reported `p02` at physics frame 245 and ordinary at frame 250. The observations document the reported contacts and credited removals over each arm's own resolution window. The tagged bounce run took 355 simulation wait ticks overall. The original seven-removal bounce run took 284 and returned to READY. Those are observed run durations.

The front-left red jar has 0.930 initial projected visibility and stayed live after the first shot. A separate replay preserved that opening and aimed directly at the red jar on shot two. It earned three stars before the third-shot grant, using two normal balls. The HUD cue was checked in source. [Original layout and collision observations](alpine_9116_return_bay.md) · [Direct two-shot route](alpine_9116_return_bay_direct.md)

## Evidence and repeat

The four native observation stages used `363168943a6dd57b77c6522ed099ffb427f30f97`, tree `4c322770e742a124f338a1d5f39dd722dff0b59b`, and Godot `4.6.stable.official.89cea1439` with Jolt at fixed 60 FPS. Each stage used its own process and XDG paths. All four exited zero and emitted resource diagnostics after the result. Preflight and postflight verified 1,146 scoped source blobs. The exact fixture and private import were removed.

The archive includes original and tagged fixtures, frozen aims and observer delta, all native traces, independent readback and portable native instructions. Verify and unpack from the repository root into a writable temporary directory. [Evidence archive](alpine_9116_return_bay_jam_goal/receipts.tar.gz)

```bash
set -euo pipefail
bundle=docs/verification/alpine_9116_return_bay_jam_goal/receipts.tar.gz
printf '%s  %s\n' b91a4f32801a41705f8b0db14b2425818f0b573b5437fed3aa5039a49dd8f66e "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
repo=$PWD
(cd "$archive" && sha256sum -c SHA256SUMS && sha256sum -c run.SHA256SUMS && python3 -B verify.py && python3 -B pair/tagged_run.py --repo "$repo" --verify-only)
```
