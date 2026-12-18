from collections.abc import Callable
from pathlib import Path

import pytest
from scrapy.http import HtmlResponse, Request


@pytest.fixture
def response_from(request: pytest.FixtureRequest) -> Callable[[str, str], HtmlResponse]:
    """Build an HtmlResponse from `fixtures/<name>` next to the calling test file."""
    fixtures = Path(request.node.path).parent / "fixtures"

    def build(name: str, url: str) -> HtmlResponse:
        body = (fixtures / name).read_bytes()
        return HtmlResponse(url=url, body=body, request=Request(url))

    return build
