#!/usr/bin/env bash
# Full product pipeline: python generator -> Godot import step (in the sandbox) -> copy results back to the repo.
#   tools/products/build.sh            # everything
#   tools/products/build.sh --only id,id # build selected products with the complete catalogue layout
#   tools/products/build.sh --no-gen   # skip the python step (reuse tools/products/build/)
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
if [[ "${1:-}" != "--no-gen" ]]; then
  python3 "$REPO/tools/products/gen_products.py" "$@"
fi
touch "$REPO/tools/products/build/.gdignore"
"$REPO/tools/sandbox.sh" products run -s res://tools/products/build_products.gd
BOX=/tmp/ssbox/products
rsync -a --delete --exclude '*.import' "$BOX/assets/products/" "$REPO/assets/products/"
rsync -a --delete --exclude '*.import' --include 'visual/***' --include 'debris/***' --exclude '*' "$BOX/scenes/products/" "$REPO/scenes/products/"
echo "products copied back to the repo"
