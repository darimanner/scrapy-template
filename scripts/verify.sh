#!/usr/bin/env bash
# Render and run the generated project's checks: scripts/verify.sh DEST [ENGINES_JSON]
# SMOKE=1 also runs the per-engine smoke checks.
set -euo pipefail

dest=${1:?usage: verify.sh DEST [ENGINES_JSON]}
engines=${2:-[]}

"$(dirname "$0")/render.sh" "$dest" "$engines"
cd "$dest"
uv sync
uv run ruff check .
uv run ruff format --check .
uv run pytest
uv run scrapy list
uvx check-jsonschema --builtin-schema vendor.dependabot .github/dependabot.yml
# The playwright cap exists only for the camoucat chain
if [[ "$engines" == *camoucat* ]]; then want=1; else want=0; fi
[ "$(grep -c 'dependency-name: playwright' .github/dependabot.yml)" = "$want" ]
git init -q
git add -A
uv run pre-commit run --all-files
if [ "${SMOKE:-0}" = 1 ]; then
  # A fresh CI runner lacks the browsers' system libraries
  if [ -n "${CI:-}" ] && grep -q '^system-deps:' Makefile; then make system-deps; fi
  make install
  make smoke
fi
