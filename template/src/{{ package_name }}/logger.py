import logging
import re
import sys

import structlog
from structlog.typing import EventDict, FilteringBoundLogger, Processor, WrappedLogger

# A lazy proxy: it picks up the config from setup_logging on first use.
log: FilteringBoundLogger = structlog.get_logger()

SECRET_PARTS = (
    "password",
    "token",
    "secret",
    "authorization",
    "api_key",
    "cookie",
    "proxy",
)
# `user:pass@` inside a URL, e.g. a proxy address printed by Scrapy or a library
URL_CREDENTIALS = re.compile(r"(?<=://)[^/\s@]+@")


def mask_secrets(_: WrappedLogger, __: str, event_dict: EventDict) -> EventDict:
    for key, value in event_dict.items():
        if any(part in key.lower() for part in SECRET_PARTS):
            event_dict[key] = "***"
        elif isinstance(value, str):
            event_dict[key] = URL_CREDENTIALS.sub("***@", value)
    return event_dict


def setup_logging(level: str, *, debug: bool) -> None:
    """Route structlog and stdlib (Scrapy, Twisted, libraries) logs through one renderer.

    Logs go to stderr: stdout stays free for `scrapy crawl -O -:json`.
    """
    shared: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
    ]
    # Masking runs last so it also sees the rendered traceback text
    renderers: list[Processor] = (
        [mask_secrets, structlog.dev.ConsoleRenderer()]
        if debug
        else [
            structlog.processors.format_exc_info,
            mask_secrets,
            structlog.processors.JSONRenderer(),
        ]
    )
    structlog.configure(
        processors=[*shared, *renderers],
        wrapper_class=structlog.make_filtering_bound_logger(level),
        logger_factory=structlog.PrintLoggerFactory(file=sys.stderr),
    )
    handler = logging.StreamHandler(sys.stderr)
    # On the handler, not the root: Scrapy resets the root level to NOTSET on every crawl
    handler.setLevel(level)
    handler.setFormatter(
        structlog.stdlib.ProcessorFormatter(
            foreign_pre_chain=[structlog.stdlib.add_logger_name, *shared],
            processors=[
                structlog.stdlib.ProcessorFormatter.remove_processors_meta,
                *renderers,
            ],
        )
    )
    logging.basicConfig(handlers=[handler], level=level, force=True)
