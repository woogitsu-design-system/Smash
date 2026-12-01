# Alpine 121/9107 depth-qualified full search evidence

This archive covers one frozen width-first attempt on the exact historical 121/9107 fixture. The staged tool checks each returned route against the target depth, opening and progress rules using its own independent exact replay. The prior 1×1 proof is comparison evidence from a separate attempt.

All three stages returned ordinary three-star wins. The 1×1 route met the depth and opening conditions but failed progress. The 3×1 and 3×5 routes met the opening and progress conditions and won below the depth window. The attempt exhausted its frozen schedule with no qualifier, using 1,236 search simulations and 13 independent replay prefixes.

The fixture and plan are exact inputs. The reached stage directories contain the original exact proof, native log and result receipt for every stage. `readback.json` is the run's original offline result. `verification.json` contains the separate offline readback of the raw run. `summary.json` retains the staged summary fields apart from the local sandbox path. `preflight.json` and `ledger.json` preserve normalized launch, restoration and cost provenance. The digest of the original host summary and terminal remain in the ledger. The report beside this archive gives commands to reproduce the pinned native attempt.

Verify the archive from its directory. The optional Git check verifies the measured source, protected runtime tree and the original evidence referenced by the comparison.

```sh
sha256sum -c SHA256SUMS
python3 -B check.py --repo /path/to/Snack-smash
```
