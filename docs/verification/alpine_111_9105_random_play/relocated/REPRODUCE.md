# Verify the one-can relocation comparison

Run this from the relocated archive directory with Bash, Python 3.11+ and GNU coreutils. The pair checker verifies both sealed receipts, reruns their validators and RNG check, and recomputes the comparison.

```bash
set -euo pipefail
sha256sum --check SHA256SUMS
(cd .. && sha256sum --check SHA256SUMS)
pair_check=$(mktemp -d)
trap 'rm -rf -- "$pair_check"' EXIT
mkdir "$pair_check/ordinary" "$pair_check/relocated"
tar -xzf ../receipt.tar.gz -C "$pair_check/ordinary"
tar -xzf receipt.tar.gz -C "$pair_check/relocated"
python3 -B compare.py --ordinary "$pair_check/ordinary" --relocated "$pair_check/relocated" \
    --ordinary-validation ../validation.json --relocated-validation validation.json \
    --ordinary-tools .. \
    --relocated-manifest-sha 527e337f3d0072b31db022f159af1ad0ed4853f59ff3c009147e02c2f42e6c0d \
    > "$pair_check/paired.recomputed.json"
gzip -dc paired.json.gz | cmp - "$pair_check/paired.recomputed.json"
```

For optional native reproduction, follow the [ordinary launcher environment](../REPRODUCE.md#optional-native-reproduction). Stage the relocated runner, driver and its exact fixture together in private scratch before running preflight. The fixture is already in the sealed receipt.

```bash
set -euo pipefail
relocation_check=$(mktemp -d /dev/shm/f9-relocation.XXXXXXXX)
mkdir "$relocation_check/inputs"
cp run.sh trace_v2.gd "$relocation_check/inputs/"
tar -xOzf receipt.tar.gz ./level_9105.json > "$relocation_check/inputs/level_9105.input.json"
bash "$relocation_check/inputs/run.sh" --preflight "$relocation_check/preflight"
bash "$relocation_check/inputs/run.sh" --run "$relocation_check/native"
(cd "$relocation_check/native" && sha256sum --check SHA256SUMS)
```

Record the new receipt separately. The archived and fresh logs represent independent native invocations.
