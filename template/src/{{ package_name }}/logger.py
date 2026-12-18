import logging
import re
import sys

import structlog
from structlog.typing import EventDict, FilteringBoundLogger, Processor, WrappedLogger

# A lazy proxy: it picks up the config from setup_logging on first use.
logger: FilteringBoundLogger = structlog.get_logger()

SECRET_PARTS = (
    "password",
    "token",
    "secret",
    "authorization",
    "api_key",
    "cookie",
    "proxy",
)
# `user:pass@` inside a URL, e.g. a proxy address printed by Scrapy or a library; greedy,
# so an `@` inside the password does not end the match early
URL_CREDENTIALS = re.compile(r"(?<=://)[^/\s]*@")


def _mask(key: str, value: object) -> object:
    if any(part in key.lower() for part in SECRET_PARTS):
        return "***"
    if isinstance(value, str):
        return URL_CREDENTIALS.sub("***@", value)
    if isinstance(value, dict):
        return {str(k): _mask(str(k), v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [_mask(key, item) for item in value]
    return value


def mask_secrets(_: WrappedLogger, __: str, event_dict: EventDict) -> EventDict:
    """Mask secret keys and URL credentials in strings, dicts and lists.

    Other objects (a Request, an exception instance) are rendered by repr after this
    runs: pass their fields, not the object.
    """
    return {key: _mask(key, value) for key, value in event_dict.items()}


def _configure_structlog(
    level: str, *, debug: bool
) -> tuple[list[Processor], list[Processor]]:
    shared: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
    ]
    # The traceback becomes text before masking, in both modes, so the mask sees it
    renderers: list[Processor] = [
        structlog.processors.format_exc_info,
        mask_secrets,
        structlog.dev.ConsoleRenderer() if debug else structlog.processors.JSONRenderer(),
    ]
    structlog.configure(
        processors=[*shared, *renderers],
        wrapper_class=structlog.make_filtering_bound_logger(level),
        logger_factory=structlog.PrintLoggerFactory(file=sys.stderr),
    )
    return shared, renderers


def setup_logging(level: str, *, debug: bool) -> None:
    """Route structlog and stdlib (Scrapy, Twisted, libraries) logs through one renderer.

    Logs go to stderr: stdout stays free for data.
    """
    shared, renderers = _configure_structlog(level, debug=debug)
    handler = logging.StreamHandler(sys.stderr)
    # Scrapy opens its own loggers at DEBUG, so the level is set on the handler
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


# Scripts that import this module without Scrapy (a CurlClient on its own) get the same
# masked JSON on stderr; setup_logging replaces it with the configured level
_configure_structlog("INFO", debug=False)
