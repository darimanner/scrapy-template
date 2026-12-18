#!/usr/bin/env bash
# Render a project, build its image and run the smoke checks inside it:
# scripts/docker-check.sh DEST [ENGINES_JSON]
set -euo pipefail

dest=${1:?usage: docker-check.sh DEST [ENGINES_JSON]}
engines=${2:-[]}
tag=scraper-check

"$(dirname "$0")/render.sh" "$dest" "$engines"
cd "$dest"
uv lock
docker build -t "$tag" .
docker run --rm "$tag" --list | grep -qx quotes
# .dockerignore keeps tests out of the image, so mount them
docker run --rm --user app \
  -v "$PWD/tests:/app/tests:ro" -v "$PWD/conftest.py:/app/conftest.py:ro" \
  --entrypoint sh "$tag" \
  -c 'cd /app && uv run --no-sync --with pytest pytest -m smoke tests/smoke -q -p no:cacheprovider'
