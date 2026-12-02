# Drop Shutter 137 exposes more of the rear jar

![The original and adjusted Drop Shutter openings](../screenshots/gameplay/candy_137_jar_comparison.png)

The rear gumball jar moves 40 mm left. The purple shutter still obscures its right side. The matched Mobile capture shows more red cap, glass and colored gumballs to the left of the box. At 540 × 960 the jar’s center projects 5.880 pixels farther left. All 1,125 changed pixels fall inside the predefined jar-and-shutter region. Both frames match in their camera, HUD, READY tick 70 and 24 visible 3D draws. [Raw Mobile frames and comparison receipts](candy_137_jar_readability/mobile-receipts.tar.gz)

Both strict settle windows passed at 0.04 mm maximum displacement. The existing full-scene aims still give three stars in three shots with credits of 1, 3 and 4. The earlier two-shot lite sequence gives only 2 and 3 credits on the shifted board. One stock lite search at beam three and five aim offsets found a three-shot line in 138 simulations. Its independent replay gave three stars with credits of 2, 3 and 4.

| Evidence | Exact result |
| --- | --- |
| Candidate JSON SHA-256 | `0d4a1f0ff9996804e68880682eaa3814f02e5ad70c20c68287f80674407d6761` |
| Native level hash | `13fad1230119b0a0` |
| New exact lite aim words, big-endian XYZ float32 | `be27f2763f8666063e4cc5fc`, `3f23d70a3f8106243eeb851f`, `bea711d63f866626bf4f15a8` |

The first setup stopped at a missing Python `Path` import before Godot started. A corrected sealed run produced the strict checks, the existing full win and the old lite miss. The separate search and replay archive includes that corrected run. The native tests and comparison used Godot 4.6 stable on Linux. [Initial setup receipt](candy_137_jar_readability/initial-runner-stop.tar.gz) · [Measured replay and search receipts](candy_137_jar_readability/lite-witness-receipts.tar.gz)

## Campaign integration

The integrated runtime verified all 140 level hashes at shared physics hash `78fe3be32d234165`. All 140 recorded lite routes replayed at three stars with zero stale hashes or failures. Level 137 won in three shots with the new hash, and the published full-scene proof again produced credits of 1, 3 and 4. All 1,189 scoped runtime files matched the reviewed Git tree before and after the four stages. [Integration logs and solution readback](candy_137_jar_readability/integration-receipts.tar.gz)
