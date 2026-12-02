## Private slot 142 · Tagged choice

This private Alpine run changed only the top-level ID of the measured seed 138/9107 fixture to 142. **Alpine lab 08** retained its 25 products, tagged quota of two from p03/p08/p09, 14 Normal rounds and 7/10 shot caps for 3★/2★. The ID-only fixture SHA-256 is `5ddd2e4930eac8b358c286f74d7658db2d11f51b97ca707e5cfee461809e40b5`. The loader used the private `data/levels/level_142.json` fallback, outside the unchanged 140-level campaign index and chapter ranges. [Sealed inputs, native logs and readback](alpine_prototypes_141_145/level_142-receipts.tar.gz)

One stock import, strict 210, strict 1,200, Full observer and Lite observer each exited 0 on Linux Godot 4.6 build `89cea1439` at source `47db7a4175e182a2829adb7236b97710be83f07c`. Both strict checks retained all 25 products at READY, with zero removal and damage, 5.17 mm maximum displacement and 0.15° maximum tilt. Full used the stock Alpine scene. Lite used the stock fallback.

Both modes reported p09 first and reached READY with only p09 credited and 13 rounds. Every route won in two Normal shots with 3★ and 12 rounds. The unused target remained active, on-platform, undamaged and uncredited at the first verdict.

| Route | Second first report | Verdict credits | Intact eligible spare | Full ticks | Lite ticks |
| --- | --- | --- | --- | --- | --- |
| Raised | p03 | p03, p09 | p08 | 141, 202 | 162, 79 |
| Ground | p08 | p08, p09 | p03 | 141, 128 | 162, 57 |

The paired results matched their same-mode 9107 launch vectors, first reports, credit masks, verdicts and elapsed ticks. Both observers used `profile:null`, and each separate disposable startup save had the same hash before and after the two routes. All 1,189 pinned paths verified before and after. The wrapper removed the private fixture and runtime and released the lease. The archive retains the import's OBJ material warnings and observer shutdown diagnostics.

The independent replay covers the private ID and exact routes. A separate targeted stock Lite run replayed the ground p08 route, won 3★ in two shots and stamped `47608be1b6851782` under physics `a143328fb2b1068f`. It temporarily appended only the unstamped 142 row in a disposable solution file, then restored that file. Campaign map integration and device play were outside both trials. [Raw stock replay and qualified solution row](alpine_prototypes_141_145/level_142-stock-stamp.tar.gz)

### Portable readback

The archive SHA-256 is `dceb5aaaa0f6919adf6a8ffa5138120f990fe14b179e4de2ecb66bc9a9fb606e`. Extract it into an empty directory and run from there with a checkout containing the pinned Git object. Readback uses Python and Git.

```sh
sha256sum -c SHA256SUMS
mkdir frozen
tar -xzf frozen-tape.tar.gz -C frozen
python3 -B frozen/alpine-142-id-only-tape.z7yr7k_2/run.py readback \
  --repo /path/to/checkout --receipts receipts \
  --manifest-sha256 64ac8017e8efb6ead80139a618a8645e4cf28dd42ed54e0473220ed2bf77a9ed > regenerated.json
cmp READBACK.json regenerated.json
```
