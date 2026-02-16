"""Модуль настройки логирования.

Автор: valderan
"""

from __future__ import annotations

import logging
import os
from pathlib import Path

DEFAULT_FALLBACK_LOG_DIR = "/tmp/hotscreen/log"


def resolve_log_dir(use_work_dir: bool) -> str:
    """Возвращает директорию логов по флагам запуска."""
    if use_work_dir:
        return os.path.join(os.getcwd(), "log")
    return DEFAULT_FALLBACK_LOG_DIR


def setup_logger(
    *,
    enable_file_log: bool,
    show_console_log: bool,
    use_work_dir: bool,
) -> logging.Logger | None:
    """Настраивает и возвращает логгер приложения при необходимости."""
    if not enable_file_log and not show_console_log:
        return None

    log_dir = resolve_log_dir(use_work_dir)
    if enable_file_log:
        Path(log_dir).mkdir(parents=True, exist_ok=True)

    log_file = os.path.join(log_dir, "screenshot_app.log")
    logger = logging.getLogger("screenshot_app")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    logger.propagate = False

    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    if enable_file_log:
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    if show_console_log:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    if not logger.handlers:
        return None

    return logger
