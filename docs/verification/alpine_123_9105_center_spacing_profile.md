# The 123/9105 center-spacing fixture still crossed quota on shot two

The independent stock profile on fixture E gave [5,9,9,10] in 197 simulations. The five-removal opening passed F5 at computed quota nine. The first crossing on shot two failed F6. This was a separate trial from the fixed D-aim comparison on E, which completed [1,4], changed the opener and stopped at its preregistered support gate. [Controlled comparison](alpine_123_9105_center_spacing.md)

The stock lite run used beam two, three offsets, a six-shot horizon and witness capture. The exact E fixture SHA-256 is 2db01d26019100c2ee50872e9329b037123aa6662ef165684042f51faf8e0716 at source 0a742e38d78b93f310c56a761770eb4d6f1df682, Godot 4.6.stable.official.89cea1439 and fixed 60 FPS. Both strict stability windows had already passed on the same fixture, engine and source. This phase reused their sealed receipts.

The exact stock depth-two witness used 02ad1ebf11c7cc3fe67f2bbf and 0e8d79bc9899893f2a1430bf in little-endian float32 X/Y/Z. It shares its first aim with the stock depth-one witness. These differ from both fixed D aims. The stock depth-two left-on-table list contains p10 as its sole counted survivor. Witness counts and aim words come from the stock profiler’s exact in-process evaluations. This trial did not independently replay the two shots or measure their product contacts.

Only the profile ran in the new private scope. It exited zero and logged a Jolt job-limit warning and engine resource diagnostics. The wrapper removed the temporary fixture, rechecked the 1,148 stock blobs and released the project/import and owned temporary stage state. Raw logs, exact witnesses and the prior comparison with profile not_run are preserved.

For offline verification, extract receipts.tar.gz and check RECEIPT_SHA256SUMS. Extract E-profile-freeze.tar.gz into a freeze directory beside evidence, check its SHA256SUMS inside freeze and run python -B profile_only.py readback --repo "$REPO" --out "$RECEIPTS/evidence/native" from that freeze.

Archive SHA-256 `b4b154aa09bbffa416a4b052f0827a1df651f39b0e88b14946afb8aee840ae2a`. [Exact profile archive](alpine_123_9105_center_spacing_profile/receipts.tar.gz)

A later fixed replay reproduced this [5,9] witness on E and measured [5,8] with p08 detached from the mast. [Detached-cap comparison](alpine_123_9105_detached_cap.md)
