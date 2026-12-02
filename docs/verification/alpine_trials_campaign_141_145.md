# Alpine Trials · campaign levels 141–145

Alpine Trials adds five levels and one map page in the existing Alpine scene. The tested campaign preserved all 140 earlier fixture files, index entries and recorded solution rows. The new page follows Second Shift, which still ends at level 140. Playable fixtures retain `world: alpine`. The map title is Alpine Trials in English and Alpejskie próby in Polish.

## Integrated stock validation

The tested commit was `05b1bf7bb81d4411bb5d499182e103cf1c267e16`. One clean headless Linux import on Godot `4.6.stable.official.89cea1439` preceded the stock suite. All 16 stock scripts passed. This includes 74 unit tests with 726 assertions, 145 solution content hashes and stability checks for all 145 levels with zero failures. The shared physics hash was `a143328fb2b1068f`.

The explicit stock Lite replay fired all 145 stored routes and won 3★ on each one in 724 shots total. It skipped zero records and found zero stale hashes or failures. Shot totals and credits matched the stored records. The solution file’s SHA-256 stayed the same. Five separate integrated Full replays also won 3★ using their independently measured exact aim sequences.

| Level | Challenge | Full cumulative credits | Stock Lite shots and credits |
| --- | --- | --- | --- |
| 141 | Clear a foreground screen to reveal a rear jar | `[1, 2]` | 2 shots, 2/2 |
| 142 | Choose between raised and grounded jam targets | `[1, 2]` on the ground route | 2 shots, 2/2 |
| 143 | Reach a percentage goal across three masts | `[4, 8, 9, 11]` | 4 shots, 12/11 |
| 144 | Break an ice trestle | `[6, 9]` | 2 shots, 10/9 |
| 145 | Aim after successive 45° table turns | `[7, 10, 15, 16]` | 5 shots, 16/16 |

The Full table records the selected integrated route per level. Separate private trials captured both alternate finishes for 142 and the difference between four shots in Full and five in Lite on 145. [Private 141](alpine_prototype_141.md) · [Private 142](alpine_prototype_142.md) · [Private 143](alpine_prototype_143.md) · [Private 144](alpine_prototype_144.md) · [Private 145](alpine_prototype_145.md)

## Old-save map behavior

Two fresh disposable saves stored the earlier campaign cap of 140. The Polish save completed levels through 139. Real pointer input opened Alpejskie próby and displayed five locked nodes. Tapping 141 kept the stock router on the map and kept 140 as the selected Play target. Both files retained their original hashes.

The English save had completed level 140. The stock map offered 141 as the next level. Its real Play button routed from the menu to level 141 in the stock Alpine scene, at READY with zero shots. Level 142 stayed locked. The save retained its previous best of 3★ in seven shots on 140, its 475 coins and its original bytes. Settings bytes also matched.

The import, stock suite, ordered Lite replay, both pointer smokes and five-route Full stage all exited zero. The test cleaned up the private project. The archive retains native diagnostics, input and output checksums and the exact tested source reconstruction. [Integrated native receipts](alpine_trials_campaign_141_145/receipts.tar.gz)

Verify the archive SHA-256 `e79fddc1412f145f366cafa20b1a1a974957d8e0e9f1462b79381c0ceab7d1b7` before extraction. `REPORT.md` in the archive gives the isolated Git reconstruction and the four offline readback commands. The integrated campaign and runtime input files are byte-identical to the tested tree.
