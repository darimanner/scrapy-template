# AGENTS.md

Copier template for Scrapy projects. Everything under `template/` is rendered into the generated project. Files at the repository root belong to the template itself and are never copied.

## Layout

- `copier.yml`: questions (`project_name`, `engines`, ...), computed answers (`package_name`, `has_browser`, `forbidden_names`) and Copier settings
- `template/`: project payload. Files ending in `.jinja` are rendered, the rest are copied as is
- `template/src/{{ package_name }}/`: the generated Scrapy package; folders and files for an engine are named `{% if 'curl_cffi' in engines %}name{% endif %}`, with `.jinja` outside the condition when the file is a template
- `template/tests/smoke/`: smoke checks, one parametrised test per selected engine
- `scripts/`: `render.sh`, `verify.sh`, `docker-check.sh` (see below)
- `.github/`: this repository's CI and Dependabot; `template/.github/` is what generated projects get

## Rules

- Python 3.14, Scrapy 2.20, uv, ruff, pytest, pre-commit. Keep `requires-python`, `.python-version` and the Dockerfile base in step. With camoucat, `requires-python` is `>=3.14,<3.15` and playwright stays below 1.63.
- No lock file in the template. Lower bounds in `template/pyproject.toml.jinja` must be older than the 7-day cooldown (`exclude-newer`) or the generated project will not lock; check this when raising one.
- Ruff runs from local pre-commit hooks (`uv run --frozen ruff`), so the `ruff` dev dependency is the single version source.
- Spiders use the async `start()` API. Parsers are tested on static HTML and never hit the network.
- Engine modules (`engines/*.py`) follow one contract: `META`, `SETTINGS`, `DEFAULT`; they never set `DOWNLOADER_MIDDLEWARES`.
- Templates use only the answers defined in `copier.yml`. Every new question needs a default so `--defaults` keeps working.
- Typography: no em or en dashes, no ellipsis character, no curly quotes, no non-breaking spaces anywhere.
- Comments only for the why; code and docs in English.

## Verify a change

Render and check the engine sets the change touches; the CI matrix covers `[]`, each single engine and all four:

```bash
scripts/verify.sh /tmp/render-none '[]'
scripts/verify.sh /tmp/render-curl '["curl_cffi"]'
SMOKE=1 scripts/verify.sh /tmp/render-all '["curl_cffi","playwright","patchright","camoucat"]'
scripts/docker-check.sh /tmp/render-docker '["playwright"]'
```

`render.sh` refuses destinations outside `/tmp`, `/private/tmp` and `$TMPDIR`, and uses `--vcs-ref HEAD`, so uncommitted template changes are included. The destination folder name becomes the project name. `SMOKE=1` downloads browsers (camoucat is 1.3 GB). Browser engines need `make install` before `make smoke`.

## What `copier update` does (verified with Copier 9.19.1 on this template)

Rendered with `["playwright"]`, committed, a user spider and a user dependency added, then `copier update --data 'engines=["camoucat"]'`: the user spider and dependency stay, `engines/camoucat.py` appears, `engines/playwright.py` is deleted, and the engine tests, smoke tests, Makefile, Dockerfile, README and CI follow the new engine set. A user dependency that sits next to a changed engine line in `pyproject.toml` ends up inside inline conflict markers (`<<<<<<< before updating`) to resolve by hand, then `make install`. Adding `curl_cffi` to `["playwright"]` updated cleanly and created `clients/`.

## Commits

Imperative mood, subject line under 72 characters, everything in English.
