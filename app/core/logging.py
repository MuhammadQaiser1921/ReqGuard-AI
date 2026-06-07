import logging

from app.core.config import settings


def configure_logging() -> None:
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    # Disable third-party HTTP client request logging to avoid printing outbound URLs.
    httpx_logger = logging.getLogger("httpx")
    httpx_logger.setLevel(logging.CRITICAL + 1)
    httpx_logger.propagate = False
    httpx_logger.disabled = True

    httpcore_logger = logging.getLogger("httpcore")
    httpcore_logger.setLevel(logging.CRITICAL + 1)
    httpcore_logger.propagate = False
    httpcore_logger.disabled = True
