# scrapy-template

[Copier](https://copier.readthedocs.io/) template for fast [Scrapy](https://scrapy.org/) scrapers on Python 3.14, managed with [uv](https://docs.astral.sh/uv/).

## What you get

- Scrapy 2.20 project in a `src/` layout, async spiders, one folder per site (`spider.py`, `parsers.py`, `items.py`, tests on saved HTML)
- optional download engines: `curl_cffi` (browser TLS fingerprint), `playwright`, `patchright`, `camoucat` (browsers), combinable, with a `CurlClient` for requests outside the scheduler
- pydantic configuration from environment variables and `.env`, a proxy for every engine
- structlog logging: JSON on stderr, console view with `LOGGER__DEBUG=true`, secrets masked, Scrapy and library logs in the same format
- `make new`, `make fixture`, `make run`, `make test`, `make smoke`, `make check`
- every run writes `data/<spider>/<time>.jsonl`
- `Dockerfile` per engine set, GitHub Actions CI, Dependabot, a 7-day dependency cooldown (`uv` `exclude-newer`)
- ruff, pre-commit, pytest; smoke checks that run every selected engine against a local server

## Usage

```bash
uvx copier copy gh:darimanner/scrapy-template my-scraper
cd my-scraper
make install
make run SPIDER=quotes
```

Copier asks for the project name (lowercase, up to 30 characters), a description, the author and the engines. `--defaults` renders a plain Scrapy project with no engines. The generated project's README covers everything else; pull later template changes with `uvx copier update`.

## This repository

- `copier.yml`: questions and Copier settings (`_subdirectory: template`)
- `template/`: what gets rendered; `.jinja` files are templates, the rest is copied. File and folder names with `{% if ... %}` appear only for the selected engines
- `scripts/render.sh DEST [ENGINES_JSON]`: render into a temporary directory (refuses anywhere else)
- `scripts/verify.sh DEST [ENGINES_JSON]`: render, then lint, test, `scrapy list` and pre-commit; `SMOKE=1` also installs browsers and runs the smoke checks
- `scripts/docker-check.sh DEST [ENGINES_JSON]`: render, build the image, run the smoke checks inside it
- `.github/workflows/ci.yml`: verifies the engine sets `[]`, each single engine and all four on pushes to `main`, pull requests and every Monday; Docker images are built on the weekly run and on demand

No lock file ships with the template: each project locks its own dependencies when it is generated.
