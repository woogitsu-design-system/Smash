# Zero-credit preparation · candidate and control results

All 24 shots in the ten published Full wins on campaign levels 131–140 added a credit. These lab designs test a different rhythm. After an opening credit, a Normal shot would move a live uncounted blocker on the table and open a previously blocked rear aim for the winning shot. [Levels 131–135](candy_second_shift_131_135.md) · [Levels 136–140](candy_second_shift_136_140.md)

## Static rejections 9236 and 9237

The 9236 layout passed the canonical validator. The modeled prep trajectory missed p03. The same frozen rear aim already selected p03 on three of five rays through the initial camera. With p02 translated in the model, the gravity-first sphere entered the tabletop at 185.56 ms before reaching p03 at 213.28 ms. [Fixture, frozen aims and static rejection](lab_zero_credit_preparation/9236-static-reject.tar.gz)

The 9237 geometry passed both modeled rear states, including all five camera rays and a 59.04 mm minimum tabletop clearance in the moved state. Its prep aim leaked one of the five rays to p03. The static follow-up 9238 kept the same geometry and used a single 4 px recenter onto p02. All five prep rays then selected p02 and the modeled prep path cleared p03 by at least 189 mm. [Preserved 9237 rejection and original aim](lab_zero_credit_preparation/9237-static-reject.tar.gz)

## Measured Full rejection 9238

Two fresh Full worlds matched the opening at READY with one credit. The opener destroyed p01, and all five rear rays selected p02 in both worlds. P03 and p04 had zero observed drift through that opening.

| Second shot | First reported body | New credit | Measured result |
| --- | --- | --- | --- |
| Control, exact rear word | p02 at +9 ticks | p03 fell at +58 | 2/2, 3★ in two shots, three rounds left |
| Separate world, exact prep word | p02 at +10 ticks | None | READY 1/2, three rounds left, preservation gate stopped the arm |

The prep shot sent p02 off the table. The tracker marked the uncounted bottle gone. At READY the body was still present, dented and undestroyed with an active collider, 11.202 m from its pre-shot position in the horizontal plane. P03 stayed uncredited while moving 6.015 mm, above the 5 mm limit. The preservation gate closed before sampling the post-prep rays or firing the rear suffix. The control recorded p02 first and a later p03 fall, leaving the intervening collision sequence unmeasured. [Exact inputs, modeled states, raw events and offline readback](lab_zero_credit_preparation/9238-full-receipts.tar.gz)

## An on-table blocker with insufficient displacement on 9239

The follow-up replaced the uncounted bottle with a stock long wooden crate, set at an oblique angle. The initial proposed crate position exposed 16.63% of the modeled rear collider. A 20 mm lateral adjustment raised this to 23.27% and passed the same static checks. The exact stock shot words and goal carried over.

Both fresh Full worlds matched the one-credit starting state. The blocked rear shot reported p02 first and added no credit, leaving p03 intact. The prep shot separately reported p02 first and scored zero. The crate stayed live and on the table, and p03 and p04 recorded zero movement. The crate reached 199.786 mm horizontal displacement during the shot and settled 77.142 mm from its pre-shot center. The predeclared 150 mm settled movement gate stopped the arm at 1/2. The run ended before the post-prep ray sample and rear suffix. [Exact crate fixture, measured poses and raw events](lab_zero_credit_preparation/9239-full-receipts.tar.gz)

A separate offline reconstruction used the bodies' actual poses at the sampled READY boundary. All five modeled rays intersected the crate before the rear jar throughout the bounded stock camera recoil and shake range. The fixed-pose result applies to that recorded settlement. [Exact raw pose, pinned camera model and reproducible bound](lab_zero_credit_preparation/9239-settled-rays-model.tar.gz)

## Changing only the preparation aim on 9241

The 9241 fixture kept the 9239 geometry, opener and blocked rear aim. The new prep word `bf06b9e33fa8f5c33f5386a9` aimed closer to the center of the crate face. Both fresh worlds matched the one-credit starting state. The blocked rear shot again reported p02 first and added no score. The preparation shot reported p02 first and scored zero, with the crate alive on the table and no observed movement of p03 or p04.

The crate settled 92.369 mm from its pre-shot center, compared with 77.142 mm on 9239. Its final X change was −39.396 mm, compared with +25.284 mm on 9239. The transient horizontal peak was 142.247 mm, compared with 199.786 mm. Both preparation arms stopped at 1/2 before the post-prep rays and rear suffix. [Exact replacement aim, native motion and original comparison](lab_zero_credit_preparation/9241-full-receipts.tar.gz)

The offline camera model applied the same bounded stock recoil and shake to the actual 9241 READY poses. All five fixed rays still intersected the crate first, with at least 18.790 mm of interior margin on the tightest ray. The result is a fixed-pose model of the recorded settlement. [Exact READY pose and reproducible camera bound](lab_zero_credit_preparation/9241-settled-rays-model.tar.gz)

### Offline readback of the 9241 native receipt

From a fresh outer native archive extraction, use a checkout containing the pinned Git objects.

```sh
sha256sum -c SHA256SUMS
mkdir -p frozen
tar -xzf frozen-tape.tar.gz -C frozen
ss_checkout=/path/to/checkout
python3 -B frozen/run.py readback --repo "$ss_checkout" \
  --manifest-sha256 c39f45247df25e7a129e3ef080fd421c155a6cadb58698a0fea65c14001fa979 \
  --receipts receipts > reproduced.json
cmp READBACK.json reproduced.json
```
