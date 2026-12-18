from collections.abc import AsyncIterator

import scrapy
from scrapy.http import Response

from .items import QuoteItem
from .parsers import next_page_url, parse_quotes


class QuotesSpider(scrapy.Spider):
    name = "quotes"
    allowed_domains = ["quotes.toscrape.com"]

    async def start(self) -> AsyncIterator[scrapy.Request]:
        yield scrapy.Request("https://quotes.toscrape.com/")

    async def parse(
        self, response: Response
    ) -> AsyncIterator[QuoteItem | scrapy.Request]:
        for item in parse_quotes(response):
            yield item
        if next_url := next_page_url(response):
            yield scrapy.Request(next_url, callback=self.parse)
