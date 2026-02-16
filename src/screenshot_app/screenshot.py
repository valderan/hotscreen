"""Модуль управления скриншотами.

Автор: valderan
"""

from __future__ import annotations

import os
import shutil
import subprocess
from datetime import datetime
from pathlib import Path


def check_scrot_available() -> bool:
    """Проверяет, доступна ли утилита ``scrot``."""
    return shutil.which("scrot") is not None


def build_screenshot_filename(now: datetime | None = None) -> str:
    """Формирует имя файла скриншота в формате ``H_M_S_MMDDYYYY.png``."""
    dt = now or datetime.now()
    return f"{dt.hour}_{dt.minute}_{dt.second}_{dt.month:02d}{dt.day:02d}{dt.year}.png"


def capture_screenshot(
    output_dir: str = "/root/scr", output_file: str | None = None
) -> str | None:
    """Создает скриншот экрана с помощью ``scrot``.

    Returns:
        Полный путь к созданному файлу или ``None`` при ошибке.
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    filename = output_file if output_file else build_screenshot_filename()
    filepath = os.path.join(output_dir, filename)

    cmd: list[str] = ["scrot"]
    cmd.append(filepath)

    try:
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        if os.path.exists(filepath):
            return filepath
        return None
    except subprocess.CalledProcessError:
        return None
    except FileNotFoundError:
        return None
