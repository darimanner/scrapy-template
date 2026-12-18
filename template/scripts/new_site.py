"""Scaffold a site folder: `python scripts/new_site.py NAME START_URL`."""

import argparse
import json
import keyword
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
# 20 chars keeps the generated import lines under the 90-char ruff limit, even with a
# 30-char package name
NAME_PATTERN = re.compile(r"[a-z][a-z0-9_]{0,19}")


def files(package: str, name: str, url: str) -> dict[str, str]:
    cls = name.title().replace("_", "")
    return {
        "__init__.py": "",
        "items.py": f"""from dataclasses import dataclass


@dataclass
class {cls}Item:
    url: str
""",
        "parsers.py": f"""from scrapy.http import Response

from .items import {cls}Item


def parse_page(response: Response) -> list[{cls}Item]:
    return [{cls}Item(url=response.url)]
""",
        "spider.py": f"""from collections.abc import AsyncIterator

import scrapy
from scrapy.http import Response

from .items import {cls}Item
from .parsers import parse_page


class {cls}Spider(scrapy.Spider):
    name = "{name}"

    async def start(self) -> AsyncIterator[scrapy.Request]:
        yield scrapy.Request(
            {json.dumps(url, ensure_ascii=False)},
        )

    async def parse(self, response: Response) -> AsyncIterator[{cls}Item]:
        for item in parse_page(response):
            yield item
""",
        "tests/test_parsers.py": f"""from collections.abc import Callable

from scrapy.http import HtmlResponse

from {package}.spiders.{name}.parsers import parse_page

ResponseFrom = Callable[[str, str], HtmlResponse]


def test_parse_page_returns_the_page_url(response_from: ResponseFrom) -> None:
    response = response_from("page.html", "https://example.com/")

    assert [item.url for item in parse_page(response)] == ["https://example.com/"]
""",
        "tests/fixtures/page.html": "<html><body></body></html>\n",
    }


def default_spiders_dir() -> Path:
    found = list((ROOT / "src").glob("*/spiders"))
    if len(found) != 1:
        raise SystemExit("Expected exactly one src/<package>/spiders, use --spiders-dir")
    return found[0]


def fail(message: str) -> int:
    print(message, file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="lowercase site name, a valid Python identifier")
    parser.add_argument("url", help="start URL of the site")
    parser.add_argument("--spiders-dir", type=Path, default=None)
    args = parser.parse_args(argv)

    if keyword.iskeyword(args.name):
        return fail(f"Invalid site name {args.name!r}: it is a Python reserved word")
    if not NAME_PATTERN.fullmatch(args.name):
        return fail(
            f"Invalid site name {args.name!r}: start with a lowercase letter, then "
            "lowercase letters, digits or _, at most 20 characters"
        )
    if urlsplit(args.url).scheme not in ("http", "https"):
        return fail(f"Invalid start URL {args.url!r}: expected http or https")

    spiders = args.spiders_dir or default_spiders_dir()
    site = spiders / args.name
    try:
        site.mkdir(parents=True)
    except FileExistsError:
        return fail(f"{site} already exists, nothing written")

    for relative, text in files(spiders.parent.name, args.name, args.url).items():
        path = site / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    print(f"Created {site}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
