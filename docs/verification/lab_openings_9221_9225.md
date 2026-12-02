# Opening and route tests for private level prototypes

These hand-authored layouts use stock scenes and Normal rounds. They test choices in aim, geometry and objectives for future level design. Each observed layout passed both 210- and 1,200-tick strict checks in Godot 4.6 stable on Linux.

| Lab fixture | Frozen observation | Result | Receipts |
| --- | --- | --- | --- |
| 9221 Apron Switch | Rail end versus left apron, goal 5/7 | Rail credited three, with a nonproduct first report. Apron reported p05 first and credited two. | [Apron Switch](lab_openings_9221_9225/apron-switch-receipts.tar.gz) |
| 9222 Four Pairs | Low pair versus a proposed high reveal, goal 6/9 | Each scored 2/6. High cleared the reserved target immediately. Low displaced the spare by 151.77 mm. | [Four Pairs](lab_openings_9221_9225/four-pairs-receipts.tar.gz) |
| 9223 Tagged Height | Ground and raised portrait approaches, tagged goal 5/7 | Each scored exactly one, with different targets and the opposite opener intact. | [Tagged Height](lab_openings_9221_9225/tagged-approaches-receipts.tar.gz) |
| 9224 Shoulder Line | Common prefix before safe and risky finishes, goal 6/8 with p09 protected | The prefix won 3★ in two shots in both runs, preserving the protected jar. | [Shoulder Line](lab_openings_9221_9225/shoulder-line-receipts.tar.gz) |
| 9225 Frost Screen | Destroy the screen and follow into the rear lane, or score directly from the rim | Screen followed by rear gave 1 and 3 credits. Rim alone gave one. | [Frost Screen](lab_openings_9221_9225/frost-screen-receipts.tar.gz) |

## Apron Switch 9221

Both Full startup checks authenticated all seven counted bodies. The rail-end Normal first reported a nonproduct at f32, then the projectile body-enter callback named p01 at f34. READY carried {p01,p02,p04}. The left-apron Normal first reported p05, destroyed it and credited p06 after a separate contact, returning READY with {p05,p06}. The rail result failed the opening criterion because it reported a nonproduct first and included p04. The apron opening met its criterion. [Exact aims, timeline and raw processes](lab_openings_9221_9225/apron-switch-receipts.tar.gz)

### Fixed rail-to-apron finish

The original rail shot reproduced its nonproduct first report and exact {p01,p02,p04} READY mask. p05 and p06 stayed live and undamaged at their exact starting poses. The live-collider clearance check qualified the original left-apron aim. Its Normal shot first reported p05 and added {p05,p06}, reaching a two-shot three-star win with p03 and p07 still live and uncredited. The standalone rail criterion failed under its original first-contact and credit conditions. [Measured two-shot route, poses and clearance gate](lab_openings_9221_9225/apron-two-shot-route-receipts.tar.gz)

### Fixed rail-to-right finish

A second full route reproduced the rail opening and all four surviving poses exactly. The right Normal first reported p07 and credited p03 and p07 at the same observed frame, reaching three-star VICTORY in two shots. The final set was {p01,p02,p03,p04,p07}. The left pair p05 and p06 stayed live, undamaged and uncredited with their exact after-opening transforms. The planned third shot stayed unfired after victory. [Alternate final mask, complete poses and raw events](lab_openings_9221_9225/apron-right-route-receipts.tar.gz)

### Both Apron Switch routes in Lite

The two fresh Lite runs consumed the exact Full aims. Each reproduced the three-credit rail opening, the distinct second-shot masks and the two-shot three-star finish. The recorded launch origins and velocities matched Full bit for bit. The right branch had a late body-enter report for the already credited p04 in Lite. It credited p03 without a p03 body-enter report. [Literal transfer, timing and masks](lab_openings_9221_9225/apron-lite-transfer-receipts.tar.gz)

### Left-first win with the same final credits

The original left aim opened a different two-shot win in Full. It reported p05 first, credited p05 and p06 and left the four rail products and p07 at their exact starting poses. The fixed rail aim followed. Its first report was a nonproduct and p01 registered a product entry two frames later. The second shot credited p02, p04 and p01 as falls. The route reached three stars with the same five IDs as the rail-to-apron finish and left p03 and p07.

The pre-shot sphere cast intersected world geometry before reaching p01. The first actual report records a nonproduct contact without identifying its collider. [Exact inputs, collision records and raw receipts](lab_openings_9221_9225/apron-left-first-receipts.tar.gz)

## Four Pairs 9222

The low arm credited only p05 and p06 and preserved the complete opposite pair. The eligible singleton p09 moved 151.77 mm and rotated 69.99°, while remaining live, undamaged and uncredited. The raised p08 sightline selected the p07 blocker at startup. The p07 shot credited p08 and p07 in that order. The reserved p08 follow-up required p08 to remain live and uncredited, so the trial ended at the first READY state. [HUD, first reports, credit events and sampled poses](lab_openings_9221_9225/four-pairs-receipts.tar.gz)

## Tagged Height 9223

Both fixed portrait camera rays selected their named jugs in the full scene. The low p01 and high p13 shots each destroyed their target and returned READY at 1/5 with eight rounds. Opposite-opener displacement was 0.042 mm after the low shot and zero after the high shot. The middle patch has static geometry evidence. The first observer stopped before checking a ray or firing because it required nine bodies on the thirteen-body fixture. The corrected observer checked the canonical roster size. The archive retains both runs. [Matched starts, exact rays and initial guard stop](lab_openings_9221_9225/tagged-approaches-receipts.tar.gz)

### Five-shot high-first route

The full-scene continuation reproduced the high opener and all twelve recorded survivor poses at first READY. The stock ray, first reported projectile contact and sole new destruction credit agreed on each target in order p13, p01, p09, p02 and p10. The five shots reached a three-star win with four rounds left. p08 and p12 remained alive and undamaged. Shot two used the original low pixel, which resolved to a world aim 3.561 mm from the independent low opener. The final three pixels came from the named bodies' current live centers. [Exact aims, timing, masks and proof](lab_openings_9221_9225/tagged-high-route-receipts.tar.gz)

### Five-shot low-first route

The low-first continuation reproduced the low opening and stayed within the shelf pose limits before the third shot. It won at three stars with four rounds left. The stock ray, first reported contact and sole new destruction credit agreed on p01, p09, p12, p02 and p10. Low-first credited p12 and spared p13. High-first credited p13 and spared p12. Both spared p08 alive and undamaged. [Exact low route and combined evidence](lab_openings_9221_9225/tagged-low-route-receipts.tar.gz)

### Exact Full routes in Lite

Two fresh Lite runs consumed the exact ten world aims from the Full wins. They reproduced both five-shot three-star finishes, each prefix mask and every first reported target. High-first spared p08 and p12. Low-first spared p08 and p13. Relative contact, tracker and first four READY times matched Full. Both last-shot victory events came 74 ticks after launch in Lite and 186 in Full. [Literal aim transfer, timing and masks](lab_openings_9221_9225/tagged-lite-transfer-receipts.tar.gz)

## Shoulder Line 9224

Both runs received the same two opening aims. The p01 shot credited all three wide-arc targets. The p04 shot credited the three center targets, taking the score from READY 3/6 directly to three-star VICTORY. The protected p09 and optional p07 and p08 kept their sampled opening poses and had no damage or credit. The finishing-shot comparison required a shared 4/6 READY state. [Credit timeline and raw processes](lab_openings_9221_9225/shoulder-line-receipts.tar.gz)

The sampled rays saw the protected product. The simulated 540×960 SubViewport uses an unscaled HUD, and its goal and Pause bounds extended past its width. Prior Mobile captures of the campaign used the root window's 1080×1920 logical canvas scaled to 540×960 output. The 9224 measurements cover the headless projection and stock physical replay in the full scene. [Headless projection](lab_openings_9221_9225/shoulder-line-receipts.tar.gz) · [Mobile root-window captures](candy_second_shift_136_140_openings.md)

### Stock Mobile opening capture

The no-shot Forward Mobile frame at READY f70 used the stock 1080×1920 logical root in a 540×960 Linux window. All 11 sampled HUD bounds fit, including Pause at x464–526 in the PNG. The sampled shield stayed clear of the HUD controls. The jar's red cap and right glass edge are visible under the shield, with some lower-left overlap from the neighboring products. The archive retains the uncropped PNG, coordinate samples and raw renderer diagnostics. [Stock opening frame and readback](lab_openings_9221_9225/shoulder-mobile-opening-receipts.tar.gz)

## Frost Screen 9225

The screen Normal reported and destroyed p01 first, its only credit. The rear target p02 kept its exact starting pose through the first READY in 89 samples. At the same locked portrait pixel the live stock ray then selected p02 instead of p01. The prescribed rear shot first reported p02 and credited p02 and p05. The screen route reached READY at 3/6. On the other fresh board a single rim shot reported and credited only p03. The tracker recorded that credit as a fall. It left both screen and rear pieces live and uncredited, with p02 moving up to 18.537 mm. [Exact shot words, rays, callbacks and watched poses](lab_openings_9221_9225/frost-screen-receipts.tar.gz)

### Rim-first continuation

A fresh Full scene reproduced the exact rim opening and all seven live READY poses. The fixed second aim selected p08 by the stock ray and first projectile report. The tracker credited p08 and p05 as falls. The observer stopped the sequence at READY 3/6 because the predeclared step required a sole p08 credit. The screen-first pair also reached 3/6, with a different mask {p01,p02,p05}.

The rim arm ended with {p03,p05,p08}. Both screen pieces remained live and uncredited. p01 kept its authored crack and p02 stayed undamaged. Shot two moved p01 up to 34.022 mm and p02 up to 56.599 mm and 7.549°. The observer recorded no new dent or break requests to either piece. [Exact rim prefix, tracker events and pose samples](lab_openings_9221_9225/frost-rim-continuation-receipts.tar.gz)

### Four-shot screen-first finish

The full continuation reproduced the screen reveal, the {p01,p02,p05} credit mask and all five live READY poses. The fixed third shot first reported p03 and credited it. The fourth first reported p06 and credited p06 and p07, reaching 6/6 and three stars with four rounds left. The credits by shot were 1, 3, 4 and 6. The victory ended the run before the planned p07 aim. p04 and p08 stayed live, undamaged and uncredited. [Exact full finish, measured events and raw receipts](lab_openings_9221_9225/frost-screen-finish-receipts.tar.gz)

### Four-shot finish in Lite

The four exact Normal aims from the Full win also gave three stars and four rounds left in Lite. The first projectile reports named p01, p02, p03 and p06. The cumulative credit counts were again 1, 3, 4 and 6, with the same IDs and credit kinds in tracker order. p04 and p08 remained live, undamaged and uncredited.

The first product reports occurred on the same recorded frames. Lite credited p06 one frame later and reached its terminal boundary ten frames earlier. Some measured contact and tracker positions differed. The archived runs establish the same contacts by product ID, objective outcome and spared pieces. [Exact inputs and raw Full and Lite receipts](lab_openings_9221_9225/frost-screen-lite-four-receipts.tar.gz)

## Split reveal static follow-up · 9226 and 9227

9222 confirmed the startup blocker, then the first raised shot credited both p07 and p08 before READY. The 9225 live reference shows a different outcome. After its screen shot, the same portrait pixel selected the surviving p02, unchanged over 89 samples, and the next shot reported p02 first. The stock 9215 paths remain the reference for direct two-credit openings and 3★ finishes.

The 9226 proposal separated a noncounting screen from the rear counting pocket and retained the six-of-nine quota. Its modeled exit corridor cleared p08 by at least 133.8 mm. Omitting the screen exposed p08 to the fixed camera ray, but the modeled ball still reached p01 first. For 9227, one frozen +130 mm X translation of the entire p01/p02 pair removed that obstruction while preserving the screen, rear target and aim words. The same shot then reached p08 first with 44.6 mm modeled clearance from other bodies. Both drafts left only 14.05% nominal p08 collider exposure, below the 20% clue threshold. Both were closed at static review and remain outside the lab registry. No native test was run for either draft.

The archive contains both rejected drafts and their raw validator and modeled logs, plus the exact historical raw receipts. SHA-256 `25e2229a9576d17c40cae4a86a395f0fc29769a70a102e760c17b6a34da312ac`. Extract and run `sha256sum -c SHA256SUMS` and `python3 -B reproduce.py`. [Portable static evidence](lab_openings_9221_9225/split-reveal-static-rejections.tar.gz)

Each archive includes a report and a command that rebuilds its measurement from the preserved native output. The reports give the pinned runtime source, predeclared gates, and diagnostic log locations.
