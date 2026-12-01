# Ice Switchbacks reached quota before its planned window

The hand-authored Alpine 9115 fixture passed both strict stability checks. Its stock lite profile recorded `[5,8,10]` in 102 simulations. The opening met the cap of five, and the computed quota of nine was reached on shot three, before the planned four-to-five-shot window. The protocol stopped before the full-scene search and replay, leaving the planned comparison with Trestle Break unmeasured. [Trestle Break reference](alpine_9118_trestle_break.md)

## Ice across separate groups

The board has 12 bodies and ten counted ice targets in four authored support groups of 3, 3, 2 and 2. Two noncounting props sit closer to the cannon than the counted targets. The authored quota is nine, with 11 ordinary rounds and five- and eight-shot star limits. Both the strict 210- and 1,200-tick checks ended READY at **0.07 mm** maximum displacement, with zero damage and removals.

As an offline check, the opening profile roster was joined to the original target IDs and support edges. Five targets were absent across three of the four authored groups.

| Authored group | Counted IDs absent from the shot-one roster |
| --- | --- |
| Right post | `p02` |
| Rear-left post | `p03`, `p09` |
| Rear seat | `p04`, `p10` |
| Near-left post | None |

Each depth's roster describes the state that set that depth's profile maximum. The roster comparison identifies which targets were absent at that endpoint. Projectile contacts, the collision sequence and the exact fixed-route prefixes remain unmeasured. The profile uses a six-shot horizon and its all-target override with beam two and three aim points per eligible body. The quota calculation takes the last available sample for this run and leaves one target of slack. These manual stages supply a bounded profile diagnostic on the authored fixture.

## Evidence and repeat

The three native stages used `3e59135fe985b07cb18780bb51e80a33143b1529`, tree `e401616fb928e408be6363415a525c50b2ac4066`, and Godot `4.6.stable.official.89cea1439` with Jolt at fixed 60 FPS. All exited zero. The profile records a Jolt job-limit warning and shutdown resource diagnostics. Postflight verified all 1,145 scoped source blobs and removal of the lab fixture. The wrapper removed the imported private project.

The archive includes the exact fixture, frozen experiment and runner, raw logs, independent roster readback and portable native instructions. Verify and unpack from the repository root into a writable temporary directory. [Evidence archive](alpine_9115_ice_switchbacks/receipts.tar.gz)

```bash
set -euo pipefail
bundle=docs/verification/alpine_9115_ice_switchbacks/receipts.tar.gz
printf '%s  %s\n' 66ed78c89c9ddedfda751a212c37375fe6d8df670a1906f0948d06e6dd176527 "$bundle" | sha256sum -c -
archive=$(mktemp -d)
tar -xzf "$bundle" -C "$archive"
(cd "$archive" && sha256sum -c SHA256SUMS && sha256sum -c frozen.SHA256SUMS && python3 -B verify.py)
```
