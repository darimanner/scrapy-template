<div align="center">

# scrapy-template

**A [Copier](https://copier.readthedocs.io/) template for fast [Scrapy](https://scrapy.org/) scrapers.**
Async spiders, browser-grade engines, typed config, structured logs, Docker and CI from the first commit.

[![CI](https://github.com/darimanner/scrapy-template/actions/workflows/ci.yml/badge.svg)](https://github.com/darimanner/scrapy-template/actions/workflows/ci.yml)
![Python 3.14](https://img.shields.io/badge/python-3.14-3776ab?logo=python&logoColor=white)
![Scrapy 2.20](https://img.shields.io/badge/scrapy-2.20-60a839)
[![uv](https://img.shields.io/badge/managed%20with-uv-de5fe9)](https://docs.astral.sh/uv/)
[![ruff](https://img.shields.io/badge/lint-ruff-261230)](https://docs.astral.sh/ruff/)

</div>

## Quick start

```bash
uvx copier copy gh:darimanner/scrapy-template my-scraper
cd my-scraper
make install
make run SPIDER=quotes
```

Copier asks for the project name (lowercase, up to 30 characters), a description, the author and the engines. `--defaults` renders a plain Scrapy project with no engines. The generated project's README covers everything else, and `uvx copier update` pulls later template changes while keeping your spiders.

## Engines

Pick any combination when generating the project; each one adds only its own code and dependencies.

| Engine | For | Docker image |
|---|---|---|
| `curl_cffi` | plain HTTP with a real browser's TLS and HTTP/2 fingerprint, plus a `CurlClient` for calls outside the scheduler | 0.68 GB |
| `playwright` | JavaScript pages in Chromium | 2.6 GB |
| `patchright` | JavaScript pages behind bot checks, patched Chromium | 3.0 GB |
| `camoucat` | fingerprint-spoofing Firefox, GeoIP when a proxy is set (telemetry off) | 6.1 GB |

No engine: 0.57 GB. Sizes are uncompressed arm64 images.

## What you get

| | |
|---|---|
| **Spiders** | async `start()`, one folder per site (`spider.py`, `parsers.py`, `items.py`), parsers tested on saved HTML, `make new` scaffolds a site and `make fixture` saves a page |
| **Config** | pydantic settings from environment variables and `.env`, grouped as `GROUP__FIELD`; a bad value stops the run naming the variable, a proxy secret is kept out of errors and logs |
| **Logging** | structlog: JSON on stderr, a console view with `LOGGER__DEBUG=true`, secrets and URL credentials masked, Scrapy and library logs in the same format |
| **Output** | every run writes `data/<spider>/<time>.jsonl` |
| **Checks** | ruff, pre-commit, pytest; `make smoke` crawls a local server with every selected engine and asserts on the items |
| **Ship** | non-root `Dockerfile` per engine set, GitHub Actions CI, Dependabot, a 7-day dependency cooldown (uv `exclude-newer`) |

Day to day: `make new`, `make fixture`, `make run`, `make test`, `make smoke`, `make check`.

## This repository

```text
copier.yml            questions, computed answers, Copier settings
template/             what gets rendered (.jinja files are templates, the rest is copied)
scripts/render.sh     render into a temporary directory
scripts/verify.sh     render, lint, test, scrapy list, pre-commit (SMOKE=1 adds browsers and smoke)
scripts/docker-check.sh   render, build the image, run the smoke checks inside it
.github/              this repository's CI and Dependabot
```

File and folder names with `{% if ... %}` exist only for the selected engines. CI verifies the engine sets `[]`, each single engine and all four on pushes to `main`, pull requests and every Monday; Docker images are built on the weekly run and on demand. See [AGENTS.md](AGENTS.md) for the rules when changing the template.

No lock file ships with the template: each project locks its own dependencies when it is generated.
