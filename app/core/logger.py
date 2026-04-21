import logging

from app.core.config import settings


def configure_logging() -> None:
    log_level = settings.log_level.upper()
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s | %(levelname)s | %(name)s | %(message)s',
    )
    logging.getLogger("uvicorn").handlers = logging.root.handlers
    logging.getLogger("uvicorn.error").handlers = logging.root.handlers
    logging.getLogger("uvicorn.access").handlers = logging.root.handlers


logger = logging.getLogger("whatsapp_notification")
