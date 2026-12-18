from scrapy.http import Response

from .items import QuoteItem


def parse_quotes(response: Response) -> list[QuoteItem]:
    return [
        QuoteItem(
            text=quote.css("span.text::text").get(default=""),
            author=quote.css("small.author::text").get(default=""),
            tags=quote.css("a.tag::text").getall(),
        )
        for quote in response.css("div.quote")
    ]


def next_page_url(response: Response) -> str | None:
    href = response.css("li.next a::attr(href)").get()
    return response.urljoin(href) if href else None
