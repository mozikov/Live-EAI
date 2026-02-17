import logging
import sys
from logging.handlers import RotatingFileHandler

logger = logging.getLogger("app_logs")
logger.setLevel(logging.DEBUG)


class InfoFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        return record.levelno == logging.INFO


class ErrorFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        return record.levelno == logging.ERROR


# info
info_handler = RotatingFileHandler("app/logs/info.log", maxBytes=1000000, backupCount=3)
info_handler.setLevel(logging.INFO)
info_handler.addFilter(InfoFilter())
info_handler.setFormatter(
    logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
)

# error
error_handler = RotatingFileHandler(
    "app/logs/error.log", maxBytes=1000000, backupCount=3
)
error_handler.setLevel(logging.ERROR)
error_handler.addFilter(ErrorFilter())
error_handler.setFormatter(
    logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
)

# stdout (docker compose logs)
stdout_handler = logging.StreamHandler(sys.stdout)
stdout_handler.setLevel(logging.DEBUG)
formatter = logging.Formatter(
    "%(asctime)s %(levelname)-8s %(pathname)s:%(lineno)d - %(funcName)s() - %(message)s"
)
stdout_handler.setFormatter(formatter)


logger.addHandler(info_handler)
logger.addHandler(error_handler)
logger.addHandler(stdout_handler)
