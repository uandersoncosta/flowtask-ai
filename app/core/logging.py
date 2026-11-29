"""
Structured Logging
==================
Configure the application's logging so that every log line is structured
(JSON, or at least a consistent key=value format).

You should implement here:
- setup_logging(): configures the root logger with the level from
  settings.LOG_LEVEL and a structured formatter
- Call setup_logging() once at application startup (app/main.py)

Then, in your modules, use the standard library logger:

    import logging
    logger = logging.getLogger(__name__)
    logger.info("task_created", extra={"task_id": str(task.id)})

Example of an expected log line:
    {"timestamp": "2026-01-01T12:00:00Z", "level": "INFO",
     "logger": "app.services.task_service", "message": "task_created",
     "task_id": "..."}

Tip: you can write a small `logging.Formatter` subclass that returns
`json.dumps(...)`, or use a library such as `python-json-logger` or `structlog`.
"""

import json
import logging
from datetime import UTC, datetime
from typing import Any

from app.config import settings


class JsonFormatter(logging.Formatter):
    """Format log records as structured JSON."""

    STANDARD_FIELDS = set(logging.makeLogRecord({}).__dict__)

    def format(self, record: logging.LogRecord) -> str:
        timestamp = (
            datetime.fromtimestamp(record.created, tz=UTC)
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z")
        )

        log_data: dict[str, Any] = {
            "timestamp": timestamp,
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        # Include additional fields passed through the extra parameter.
        for key, value in record.__dict__.items():
            if key not in self.STANDARD_FIELDS and not key.startswith("_"):
                log_data[key] = value

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        if record.stack_info:
            log_data["stack_info"] = self.formatStack(record.stack_info)

        return json.dumps(log_data, ensure_ascii=False, default=str)


def setup_logging() -> None:
    """Configure application and Uvicorn loggers with structured JSON output."""
    root_logger = logging.getLogger()

    log_level = getattr(
        logging,
        settings.LOG_LEVEL.upper(),
        logging.INFO,
    )

    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())

    root_logger.setLevel(log_level)
    root_logger.handlers.clear()
    root_logger.addHandler(handler)

    # Apply the same JSON formatter to Uvicorn loggers.
    for logger_name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        uvicorn_logger = logging.getLogger(logger_name)
        uvicorn_logger.setLevel(log_level)
        uvicorn_logger.handlers.clear()
        uvicorn_logger.addHandler(handler)
        uvicorn_logger.propagate = False
