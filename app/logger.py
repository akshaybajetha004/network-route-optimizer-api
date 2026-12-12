import os
from loguru import logger
from app.config import settings

os.makedirs(settings.LOG_DIR, exist_ok=True)

app_log_file = os.path.join(settings.LOG_DIR, "app.log")
error_log_file = os.path.join(settings.LOG_DIR, "error.log")

log_format = "{time:YYYY-MM-DD HH:mm:ss} | {level} | {thread} | {module}:{line} | {message}"

logger.remove()

logger.add(
    app_log_file,
    format=log_format,
    filter=lambda record: record["extra"].get("log_type") == "app",
    enqueue=True,
)

logger.add(
    error_log_file,
    format=log_format,
    level="ERROR",
    enqueue=True,
)

logger = logger.bind(log_type="app")
