"""Модуль парсинга аргументов командной строки.

Автор: valderan
"""

from __future__ import annotations

import argparse


def create_parser() -> argparse.ArgumentParser:
    """Создает и возвращает парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Приложение для автоматического создания скриншотов"
    )

    cron_group = parser.add_argument_group("cron", "Управление задачами cron")
    cron_group.add_argument(
        "--cron",
        action="store_true",
        help="Включить режим управления задачами cron",
    )
    cron_group.add_argument(
        "--add",
        metavar="TIME",
        help=(
            "Добавить или обновить задачу cron с указанным временем "
            "(например, '* * * * *' или алиас 'every_minute')"
        ),
    )
    cron_group.add_argument(
        "--every",
        type=int,
        metavar="MINUTES",
        help="Добавить задачу с интервалом в минутах (например: 10)",
    )
    cron_group.add_argument(
        "--daily-at",
        metavar="HH:MM",
        help="Добавить ежедневную задачу на конкретное время (например: 23:30)",
    )
    cron_group.add_argument(
        "--weekly-at",
        nargs=2,
        metavar=("DAY", "HH:MM"),
        help=("Добавить еженедельную задачу: день и время (например: sun 02:00)"),
    )
    cron_group.add_argument(
        "--delete",
        action="store_true",
        help="Удалить задачу cron этого проекта",
    )

    parser.add_argument(
        "--capture",
        action="store_true",
        help="Создать скриншот (используется cron)",
    )
    parser.add_argument(
        "-o",
        "--output-file",
        metavar="FILENAME",
        help="Имя файла скриншота (только для ручного --capture)",
    )
    parser.add_argument(
        "--path",
        metavar="DIR",
        help="Директория для скриншотов (например: /root/scr)",
    )
    parser.add_argument(
        "--log",
        action="store_true",
        help="Включить логирование в файл",
    )
    parser.add_argument(
        "--log-work-dir",
        action="store_true",
        help="Сохранять лог в рабочем каталоге (./log)",
    )
    parser.add_argument(
        "--log-show",
        action="store_true",
        help="Показывать лог-сообщения в терминале",
    )

    return parser
