## Private slot 143 · Alpine Nine-round Masts

The private fixture changes the top-level ID of the measured seed 124 / lab 9105 nine-round board to 143. It preserves the existing Alpine scene, 24 products, a 91% goal requiring 11 of 12 eligible products, nine Normal rounds and 6/9 shot caps for 3★/2★. The stock loader opened data/levels/level_143.json directly with 143 absent from the unchanged 140-level campaign index. Both modes used profile:null in the isolated runtime. [Sealed inputs, native logs and readback](alpine_prototypes_141_145/level_143-receipts.tar.gz)

All five V2 stages exited zero on Linux Godot 4.6 build 89cea1439 at source 4ad75d0b82f9197d4c43ae4a8cd89bcc3231d7a6. Both strict checks retained 24 bodies at READY with 2.23 mm maximum displacement, 0.07° maximum tilt and no removal or damage at 210 and 1,200 ticks.

| Archived route on private 143 | Credits at each prefix | Actual shots | Final result | Rounds remaining |
| --- | --- | ---: | --- | ---: |
| Full, stock Alpine scene with HUD off | [4, 8, 9, 11] | 4 | VICTORY, 3★ | 5 |
| Lite, stock fallback | [3, 7, 10, 12] | 4 | VICTORY, 3★ | 5 |

Each mode used its own archived aim words and reproduced its earlier lab credit counts at every prefix. The final Full mask leaves p01 uncredited, and the Lite mask includes all 12 eligible IDs. Prefixes use separate fresh simulation worlds. The earlier lab archive also retains the unsuccessful literal Lite-to-Full transfer. The 143 tape did not rerun that cross-mode route.

The first observer seal passed both strict checks but stopped before firing in both modes. Its raw marker records a prefix-one load gate. V2 samples Gameplay identity after the first process-frame boundary and records the active initialization state. All eight V2 prefix worlds initialized immediately at creation, with zero additional wait. The exact V1 startup receipt remains available. [First initialization stop, zero shots](alpine_prototypes_141_145/level_143-initialization-stop.tar.gz)

The wrapper verified all 1,189 scoped stock paths before and after the run, then removed the private overlay and runtime. It retained the import diagnostics and the Lite process’s shutdown diagnostics. A later targeted stock Lite replay won 3★ in four shots with 12 credits for quota 11 and stamped `208d5c104221ff7f` under physics `a143328fb2b1068f`. The runner restored the disposable stock solution file after capturing the new row. [Raw stock replay and qualified solution row](alpine_prototypes_141_145/level_143-stock-stamp.tar.gz) Map integration, campaign progression, and device testing remain outside this verification.

### Portable readback

The V2 archive SHA-256 is ec9d5329b48777bad3cd4c859a02179ac93e12d80e65622538b0328e105be279. The first initialization-stop archive SHA-256 is 36be8d59a4f7de408d61b880cd84f3ee4b50c6c695b16ab094223ddfad4f2bb1. Extract each in an empty directory and run with a checkout containing the pinned Git object and the matching Godot binary available.

```sh
sha256sum -c SHA256SUMS
mkdir frozen
tar -xzf frozen-tape.tar.gz -C frozen --strip-components=1
python3 -B frozen/run.py readback --repo /path/to/checkout --godot /path/to/godot \
  --manifest-sha256 13e27bc43efcbfecc3056f2f82c76d51c0eeaaede3f7c2e647fb2ff391fd35bd \
  --receipts receipts > reproduced.json
cmp READBACK.json reproduced.json
```

Use the same commands with manifest f47d0ac9e2dc9ae0c1230d4997c12264a6d0ceb860bcf2315c55f2dbd171a541 for the separate first initialization-stop archive.
