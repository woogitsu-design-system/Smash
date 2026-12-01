# Frost Fork's exact aims replay to three stars in stock full scenes

The stock replay driver reproduced both credit sequences on the precracked 9112 Frost Fork fixture. The cookie route first credited three ice pieces and won in two shots. The slab route first credited one and won in three. Both matched the earlier policy-run profiles and earned three stars using only their archived world-space aims. [Stock replay receipts](alpine_9112_frost_fork_fixed/receipts.tar.gz) · [Earlier precracked trial](alpine_9112_frost_fork_cracked.md)

| Route | Exact aim words, big-endian float32 x/y/z | Stock cumulative credits | Stock result |
| --- | --- | --- | --- |
| Cookie | `bf0f5c293f8666663f0a3d71` → `3f23d70a3f7851eb3e800000` | `[3,4]` | Three stars |
| Slab | `3f23d70a3f7851ec3e800000` → `3ed70a3d3f7fffffbee147ae` → `bf0a3d733f8e147a3e6b8529` | `[1,2,5]` | Three stars |

The fixture's SHA-256 is `49289f27cd63726002c2b16401c6e2a53b4b7233a52ce07e979da3fa1dbaa603`. It retains the authored crack on ice slab `p05`, four-of-five ice quota, eight ordinary rounds, and five- and seven-shot star thresholds. The two proof JSONs decode the exact aim words from the measured route archive. No live actor selection supplied aims during this replay. [Frozen fixture and aim proofs](alpine_9112_frost_fork_fixed/receipts.tar.gz)

Each arm used a separate Godot 4.6 process at fixed 60 FPS with the stock `tools/gameplay/gen/replay_progress.gd` entry point and `SOLVE_REAL=1` for a full scene with the HUD off. Each driver call evaluates each prefix in a fresh world. The two stages used five worlds and nine launches in total, including repeated prefixes. `won:true` signifies that all listed aims fired and the final world reached three-star victory. The logged counts measure each prefix and final result. First-contact identities and destruction flags come from the earlier measured precracked trial. Manual touch and device play remain unmeasured. [Raw logs](alpine_9112_frost_fork_fixed/receipts.tar.gz) · [Earlier contact evidence](alpine_9112_frost_fork_cracked.md)

The replay used source `987a2fe14f9ee437b9402c6b6816565bba98d049`, tree `7f1c6178ae3e373028f751a17b146ff1d1542a87`. Both replay stages exited zero and retained stock shutdown resource diagnostics. The private fixture, project, and generated state were removed, and 1,148 scoped source blobs passed postflight verification. [Runtime and cleanup receipts](alpine_9112_frost_fork_fixed/receipts.tar.gz)

The extracted bundle verifies with `sha256sum -c SHA256SUMS` and `python3 -B frozen/run.py readback --out evidence/native`. Terminal SHA-256 is `aa77a597dd12feb31c91bc68ed950608f97e31480f6510ad527c3917ec522e92`. Archive SHA-256 is `8e161cf3bb178ae559a4ce00d38e2d8a04a7ef55821974b62dcf8e880298f878`. [Verified archive](alpine_9112_frost_fork_fixed/receipts.tar.gz)
