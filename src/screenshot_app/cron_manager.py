"""Модуль управления задачами cron.

Автор: valderan
"""

from __future__ import annotations

import os
import re
import shlex
import subprocess
import tempfile


class CronManager:
    """Класс для управления задачами cron"""

    # Маркеры для идентификации задач проекта
    TASK_START_MARKER = "# SCREENSHOT_APP_TASK_START"
    TASK_END_MARKER = "# SCREENSHOT_APP_TASK_END"

    def __init__(self) -> None:
        """Инициализирует менеджер cron."""

    def get_crontab(self) -> str:
        """Получает текущее содержимое crontab."""
        try:
            result = subprocess.run(
                ["crontab", "-l"], capture_output=True, text=True, check=True
            )
            return result.stdout
        except subprocess.CalledProcessError as exc:
            if "no crontab for" in (exc.stderr or "").lower():
                return ""
            raise

    def set_crontab(self, cron_content: str) -> bool:
        """
        Устанавливает новое содержимое crontab

        Args:
            cron_content: новое содержимое crontab

        Returns:
            bool: True, если успешно установлено
        """
        temp_filename: str | None = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", delete=False) as temp_file:
                temp_file.write(cron_content)
                temp_filename = temp_file.name

            subprocess.run(["crontab", temp_filename], check=True)
            return True
        except (subprocess.CalledProcessError, OSError):
            return False
        finally:
            if temp_filename and os.path.exists(temp_filename):
                os.unlink(temp_filename)

    def parse_cron_time_alias(self, time_alias: str) -> str | None:
        """
        Преобразует удобные алиасы в стандартный cron формат

        Args:
            time_alias: алиас или стандартный cron формат

        Returns:
            str: стандартный cron формат или None, если неверный формат
        """
        aliases = {
            "every_minute": "* * * * *",
            "every_5_minutes": "*/5 * * * *",
            "every_10_minutes": "*/10 * * * *",
            "every_15_minutes": "*/15 * * * *",
            "every_30_minutes": "*/30 * * * *",
            "hourly": "0 * * * *",
            "daily": "0 0 * * *",
            "weekly": "0 0 * * 0",
            "monthly": "0 0 1 * *",
        }

        if time_alias in aliases:
            return aliases[time_alias]

        cron_pattern = (
            r"^(\*|[0-9,*/-]+)\s+(\*|[0-9,*/-]+)\s+(\*|[0-9,*/-]+)\s+"
            r"(\*|[0-9,*/-]+)\s+(\*|[0-9,*/-]+)$"
        )
        if re.match(cron_pattern, time_alias.strip()):
            return time_alias.strip()

        return None

    def remove_project_tasks(self, cron_content: str) -> str:
        """
        Удаляет все задачи проекта из содержимого crontab

        Args:
            cron_content: текущее содержимое crontab

        Returns:
            str: обновленное содержимое без задач проекта
        """
        lines = cron_content.split("\n")
        filtered_lines = []
        in_project_task_block = False

        for line in lines:
            normalized = line.strip()

            if normalized.startswith(self.TASK_START_MARKER):
                in_project_task_block = True
            elif normalized.startswith(self.TASK_END_MARKER):
                in_project_task_block = False
            elif not in_project_task_block:
                filtered_lines.append(line)

        return "\n".join(filtered_lines)

    def add_task(
        self,
        time_format: str,
        executable_path: str,
        output_dir: str = "/root/scr",
        display: str | None = None,
        xauthority: str | None = None,
        enable_log: bool = False,
        show_log: bool = False,
        use_log_work_dir: bool = False,
    ) -> bool:
        """
        Добавляет задачу в cron

        Args:
            time_format: формат времени cron
            executable_path: абсолютный путь к бинарнику/исполняемому файлу
            output_dir: директория для скриншотов
            display: значение DISPLAY для запуска из cron
            xauthority: значение XAUTHORITY для запуска из cron
            enable_log: передать флаг --log в команду cron
            show_log: передать флаг --log-show в команду cron
            use_log_work_dir: передать флаг --log-work-dir в команду cron

        Returns:
            bool: True, если задача успешно добавлена
        """
        cron_time = self.parse_cron_time_alias(time_format)
        if cron_time is None:
            return False

        executable_quoted = shlex.quote(executable_path)
        output_quoted = shlex.quote(output_dir)

        env_parts: list[str] = []
        if display:
            env_parts.append(f"DISPLAY={shlex.quote(display)}")
        if xauthority:
            env_parts.append(f"XAUTHORITY={shlex.quote(xauthority)}")

        flag_parts: list[str] = []
        if enable_log:
            flag_parts.append("--log")
        if show_log:
            flag_parts.append("--log-show")
        if use_log_work_dir:
            flag_parts.append("--log-work-dir")

        flags_segment = f" {' '.join(flag_parts)}" if flag_parts else ""
        env_segment = f"{' '.join(env_parts)} " if env_parts else ""
        work_dir_prefix = ""
        if use_log_work_dir:
            work_dir_prefix = f"cd {output_quoted} && "

        capture_cmd = (
            f"{work_dir_prefix}{env_segment}{executable_quoted} --capture --path "
            f"{output_quoted}{flags_segment}"
        )
        cron_command = f"/bin/sh -lc {shlex.quote(capture_cmd)}"

        current_crontab = self.get_crontab()
        cleaned_crontab = self.remove_project_tasks(current_crontab)

        new_task = (
            f"{self.TASK_START_MARKER}\n"
            f"{cron_time} {cron_command}\n"
            f"{self.TASK_END_MARKER}\n"
        )
        updated_crontab = (cleaned_crontab.rstrip() + "\n" + new_task).lstrip("\n")

        return self.set_crontab(updated_crontab)

    def remove_task(self) -> bool:
        """
        Удаляет все задачи проекта из cron

        Returns:
            bool: True, если задачи успешно удалены
        """
        current_crontab = self.get_crontab()

        cleaned_crontab = self.remove_project_tasks(current_crontab)

        return self.set_crontab(cleaned_crontab)

    def list_tasks(self) -> list[str]:
        """
        Возвращает список задач проекта из cron

        Returns:
            list[str]: список задач проекта
        """
        current_crontab = self.get_crontab()
        lines = current_crontab.split("\n")

        project_tasks = []
        in_project_task_block = False
        current_task: list[str] = []

        for line in lines:
            stripped_line = line.strip()

            if stripped_line.startswith(self.TASK_START_MARKER):
                in_project_task_block = True
                current_task = []
            elif stripped_line.startswith(self.TASK_END_MARKER):
                in_project_task_block = False
                if current_task:
                    project_tasks.extend(current_task)
            elif in_project_task_block:
                current_task.append(line)

        return [task.strip() for task in project_tasks if task.strip()]
