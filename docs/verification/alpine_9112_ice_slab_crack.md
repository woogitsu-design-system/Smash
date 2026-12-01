# A visible crack on Frost Fork's ice slab

The ice slab now shows a dark, uneven seam when the level starts it cracked or a hit puts it in the damaged state. Its damaged mesh uses one surface and the existing ice atlas. It has 1,144 triangles within the same 0.80 × 0.20 × 0.60 m envelope. [Product generator](../../tools/products/gen_products.py) · [Product scene](../../scenes/products/visual/ice_slab.tscn)

The left image shows the original asset on the precracked fixture. The right shows the generated damaged mesh. Both Forward Mobile captures used the full 540 × 960 gameplay Window in READY at physics tick 70 with the same camera and poses, 0/4 ice credits, eight normal rounds and 25 visible 3D draw calls. All 6,965 changed pixels were in the slab region. The seam reads most strongly on the front face. [Frost Fork fixture and exact routes](alpine_9112_frost_fork_cracked.md)

![Frost Fork opening with the original slab on the left and visibly cracked slab on the right](../screenshots/gameplay/alpine_9112_ice_slab_crack.png)

The targeted product generator produced identical atlas images, initial slab mesh and debris exports, and catalog bytes across the two builds. The stock product catalog passed 4,597 checks, including the authored fresh and cracked visibility check. The exact Frost Fork aims reproduced `[3,4]` and `[1,2,5]` with three stars on both routes. The captures and replays ran in Godot 4.6 on Linux. [Fixed-aim baseline](alpine_9112_frost_fork_fixed.md) · [Play the lab](alpine_lab_play.md)

The receipt archive verifies after extraction with `sha256sum -c RECEIPT_SHA256SUMS` and `python3 -B readback.py | cmp - readback.json`. Archive SHA-256 is `5545f1d2638a4f4d248e114f4999d3f5175877cda5015247a40421d4e085276e`. [Build and comparison receipts](alpine_9112_ice_slab_crack/receipts.tar.gz)
