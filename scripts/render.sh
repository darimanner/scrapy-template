#!/usr/bin/env bash
# Render the template into a fresh temp directory: scripts/render.sh DEST [ENGINES_JSON]
set -euo pipefail

dest=${1:?usage: render.sh DEST [ENGINES_JSON]}
engines=${2:-[]}

# Resolve first so `..` and symlinks cannot escape; the rm below must never see a bare temp root.
dest=$(python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "$dest")
tmp_roots=(/tmp /private/tmp)
if [ -n "${TMPDIR:-}" ]; then
  tmp_roots+=("$(python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "$TMPDIR")")
fi

allowed=0
for root in "${tmp_roots[@]}"; do
  case "$dest" in "$root"/?*) allowed=1 ;; esac
done
if [ "$allowed" != 1 ]; then
  echo "refusing DEST outside a temp dir: $dest" >&2
  exit 2
fi

root=$(cd "$(dirname "$0")/.." && pwd)
rm -rf "$dest"
uvx copier copy --defaults --vcs-ref HEAD --data "engines=$engines" "$root" "$dest"
