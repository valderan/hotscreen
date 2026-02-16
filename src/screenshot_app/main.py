"""Главный модуль приложения для автоматического создания скриншотов.

Автор: valderan
"""

from __future__ import annotations

import argparse
import logging
import os
import re
import shutil
import sys
from pathlib import Path
from typing import NoReturn

from screenshot_app.cli_parser import create_parser
from screenshot_app.cron_manager import CronManager
from screenshot_app.logger import resolve_log_dir, setup_logger
from screenshot_app.screenshot import capture_screenshot, check_scrot_available


def main() -> None:
    """Основная точка входа в приложение."""
    parser = create_parser()
    args = parser.parse_args()

    _validate_args(parser, args)

    if args.log_work_dir and not args.log:
        print("Предупреждение: параметр --log-work-dir работает только вместе с --log")

    logger = setup_logger(
        enable_file_log=args.log,
        show_console_log=args.log_show,
        use_work_dir=args.log_work_dir,
    )

    _log_info(logger, "Запуск приложения для автоматического создания скриншотов")

    if args.log and not validate_log_dir(resolve_log_dir(args.log_work_dir)):
        _fail("Не удалось подготовить директорию логов", logger)

    if args.cron:
        _handle_cron_mode(args, logger)
        return

    if args.capture:
        _handle_capture_mode(args, logger)
        return

    parser.print_help()


def _validate_args(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    """Проверяет корректность комбинаций аргументов CLI."""
    schedule_options_count = _schedule_options_count(args)

    if (
        args.add or args.delete or args.every or args.daily_at or args.weekly_at
    ) and not args.cron:
        parser.error(
            "Параметры расписания и --delete можно использовать только вместе с --cron"
        )

    if schedule_options_count > 1:
        parser.error(
            "Используйте только один формат расписания: "
            "--add, --every, --daily-at или --weekly-at"
        )

    if args.every is not None and not 1 <= args.every <= 59:
        parser.error("Параметр --every должен быть в диапазоне от 1 до 59 минут")

    if args.daily_at is not None and not is_valid_time(args.daily_at):
        parser.error("Параметр --daily-at должен быть в формате HH:MM")

    if args.weekly_at is not None:
        day, weekly_time = args.weekly_at
        if day.lower() not in WEEKDAY_TO_CRON:
            parser.error("Параметр DAY для --weekly-at: mon,tue,wed,thu,fri,sat,sun")
        if not is_valid_time(weekly_time):
            parser.error("Параметр TIME для --weekly-at должен быть в формате HH:MM")

    if args.capture and not args.path:
        parser.error("Параметр --path обязателен при использовании --capture")

    if args.cron and schedule_options_count == 1 and not args.path:
        parser.error("Параметр --path обязателен при добавлении задачи в cron")

    if args.output_file and not args.capture:
        parser.error("Параметр -o/--output-file можно использовать только с --capture")

    if args.cron and args.output_file:
        parser.error("Параметр -o/--output-file не используется в режиме --cron")

    if args.output_file and not is_safe_output_filename(args.output_file):
        parser.error(
            "Имя файла для -o содержит недопустимые символы "
            "(запрещены '..', '/', '\\0')"
        )


def _handle_cron_mode(args: argparse.Namespace, logger: logging.Logger | None) -> None:
    """Обрабатывает режим управления cron."""
    cron_manager = CronManager()
    project_root = Path(__file__).resolve().parents[2]
    schedule = build_schedule_expression(args)

    if schedule is not None:
        output_path = args.path

        _log_info(logger, "Добавление задачи в cron с временем: %s", schedule)
        _ensure_display_or_cleanup(
            cron_manager,
            logger,
            "Для добавления задачи cron нужен активный X-сеанс (переменная DISPLAY).",
        )

        if not check_scrot_available():
            _fail(
                "Утилита scrot не найдена. "
                "Установите её командой: sudo apt-get install scrot",
                logger,
            )

        if output_path is None:
            _fail("Не указан путь для сохранения скриншотов", logger)

        if not validate_output_dir(output_path):
            _fail(f"Нет прав на запись в директории {output_path}", logger)

        executable_path = resolve_cron_executable(project_root)
        if executable_path is None:
            _fail(
                "Не найден исполняемый файл hotscreen для cron. "
                "Соберите бинарник (./build.sh) или добавьте hotscreen в PATH.",
                logger,
            )

        if cron_manager.add_task(
            schedule,
            executable_path,
            output_path,
            display=os.environ.get("DISPLAY"),
            xauthority=os.environ.get("XAUTHORITY"),
            enable_log=args.log,
            show_log=args.log_show,
            use_log_work_dir=args.log_work_dir,
        ):
            message = f"Задача успешно добавлена в cron: {schedule}"
            _log_info(logger, message)
            print(message)
            return

        _fail("Не удалось добавить задачу в cron. Проверьте формат расписания.", logger)

    if args.delete:
        _log_info(logger, "Удаление задач проекта из cron")
        if cron_manager.remove_task():
            message = "Задачи проекта успешно удалены из cron"
            _log_info(logger, message)
            print(message)
            return
        _fail("Не удалось удалить задачи из cron", logger)

    _log_info(logger, "Получение списка задач проекта из cron")
    tasks = cron_manager.list_tasks()
    if tasks:
        print("Текущие задачи проекта в cron:")
        for task in tasks:
            print(f"  {task}")
    else:
        print("Задачи проекта в cron не найдены")


def _handle_capture_mode(
    args: argparse.Namespace, logger: logging.Logger | None
) -> None:
    """Обрабатывает режим создания скриншота."""
    cron_manager = CronManager()
    output_path = args.path
    if output_path is None:
        _fail("Не указан путь для сохранения скриншотов", logger)

    _log_info(logger, "Запуск процесса создания скриншота")
    _ensure_display_or_cleanup(
        cron_manager,
        logger,
        "Для создания скриншота нужен активный X-сеанс (переменная DISPLAY).",
    )

    if not check_scrot_available():
        _fail(
            "Утилита scrot не найдена. "
            "Установите её командой: sudo apt-get install scrot",
            logger,
        )

    if not validate_output_dir(output_path):
        _fail(f"Нет прав на запись в директории {output_path}", logger)

    result = capture_screenshot(output_dir=output_path, output_file=args.output_file)
    if result:
        message = f"Скриншот успешно создан: {result}"
        _log_info(logger, message)
        print(message)
        return

    _fail("Не удалось создать скриншот", logger)


def _log_info(logger: logging.Logger | None, message: str, *args: object) -> None:
    """Пишет информационное сообщение в лог, если логирование включено."""
    if logger is not None:
        logger.info(message, *args)


def _log_error(logger: logging.Logger | None, message: str) -> None:
    """Пишет ошибку в лог, если логирование включено."""
    if logger is not None:
        logger.error(message)


def _ensure_display_or_cleanup(
    cron_manager: CronManager, logger: logging.Logger | None, error_message: str
) -> None:
    """Проверяет DISPLAY и удаляет cron-задачу проекта при его отсутствии."""
    if os.environ.get("DISPLAY"):
        return

    removed = cron_manager.remove_task()
    if removed:
        _fail(f"{error_message} Задача проекта в cron удалена.", logger)
    _fail(
        f"{error_message} Не удалось удалить задачу проекта из cron автоматически.",
        logger,
    )


def _fail(message: str, logger: logging.Logger | None) -> NoReturn:
    """Логирует ошибку (если включено) и завершает работу приложения."""
    _log_error(logger, message)
    print(message)
    raise SystemExit(1)


def validate_output_dir(output_dir: str) -> bool:
    """Проверяет возможность записи в директорию скриншотов."""
    try:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        probe = os.path.join(output_dir, ".permission_test")
        with open(probe, "w", encoding="utf-8") as file:
            file.write("test")
        os.remove(probe)
        return True
    except (PermissionError, OSError):
        return False


def validate_log_dir(log_dir: str) -> bool:
    """Проверяет возможность записи в директорию логов."""
    try:
        Path(log_dir).mkdir(parents=True, exist_ok=True)
        probe = os.path.join(log_dir, ".permission_test")
        with open(probe, "w", encoding="utf-8") as file:
            file.write("test")
        os.remove(probe)
        return True
    except (PermissionError, OSError):
        return False


def is_safe_output_filename(filename: str) -> bool:
    """Проверяет, что имя файла не содержит опасных последовательностей."""
    if "\x00" in filename:
        return False
    if ".." in filename:
        return False
    if "/" in filename or "\\" in filename:
        return False
    return bool(filename.strip())


WEEKDAY_TO_CRON = {
    "sun": 0,
    "mon": 1,
    "tue": 2,
    "wed": 3,
    "thu": 4,
    "fri": 5,
    "sat": 6,
}


def _schedule_options_count(args: argparse.Namespace) -> int:
    """Возвращает количество заданных вариантов расписания."""
    options = [
        args.add is not None,
        args.every is not None,
        args.daily_at is not None,
        args.weekly_at is not None,
    ]
    return sum(options)


def is_valid_time(value: str) -> bool:
    """Проверяет корректность времени в формате HH:MM."""
    if not re.fullmatch(r"\d{2}:\d{2}", value):
        return False
    hour, minute = value.split(":", maxsplit=1)
    return 0 <= int(hour) <= 23 and 0 <= int(minute) <= 59


def build_schedule_expression(args: argparse.Namespace) -> str | None:
    """Строит cron-выражение из аргументов расписания."""
    if args.add is not None:
        return str(args.add)

    if args.every is not None:
        return f"*/{args.every} * * * *"

    if args.daily_at is not None:
        hour, minute = args.daily_at.split(":", maxsplit=1)
        return f"{int(minute)} {int(hour)} * * *"

    if args.weekly_at is not None:
        day, weekly_time = args.weekly_at
        hour, minute = weekly_time.split(":", maxsplit=1)
        day_number = WEEKDAY_TO_CRON[day.lower()]
        return f"{int(minute)} {int(hour)} * * {day_number}"

    return None


def resolve_cron_executable(project_root: Path) -> str | None:
    """Определяет путь к исполняемому файлу для запуска из cron."""
    in_path = shutil.which("hotscreen")
    if in_path:
        return str(Path(in_path).resolve())

    if getattr(sys, "frozen", False):
        return str(Path(sys.executable).resolve())

    local_binary = project_root / "dist" / "hotscreen"
    if local_binary.is_file() and os.access(local_binary, os.X_OK):
        return str(local_binary.resolve())

    return None


if __name__ == "__main__":
    main()
