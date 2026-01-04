import logging
from logging.config import dictConfig


def setup_logging(settings):
    """
    Configure structured application logging.
    """

    dictConfig({
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "format": (
                    "%(asctime)s "
                    "%(levelname)s "
                    "%(name)s "
                    "%(message)s"
                )
            }
        },
        "handlers": {
            "default": {
                "class": "logging.StreamHandler",
                "formatter": "default",
            }
        },
        "root": {
            "level": "INFO",
            "handlers": ["default"],
        },
    })

    logging.getLogger(__name__).info(
        "Logging initialized (%s)", settings.environment
    )
