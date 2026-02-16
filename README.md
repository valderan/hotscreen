# hotscreen

English version: [README_en.md](README_en.md)

`hotscreen` — утилита для Linux, которая делает скриншоты через `scrot`,
управляет задачей в `cron` и собирается в один бинарный файл.

## Возможности
- Ручное создание скриншота.
- Сохранение файла в формате `<H_M_S_MMDDYYYY>.png`.
- Пользовательское имя файла через `-o` в ручном режиме.
- Добавление, обновление, просмотр и удаление cron-задачи проекта.
- Гарантия единственной cron-задачи проекта (без дубликатов).
- Опциональное логирование: в файл, в консоль, или оба варианта сразу.

## Требования
- Linux
- Python `3.13+`
- `uv`
- `scrot`

Установка `scrot`:

```bash
sudo apt-get update
sudo apt-get install -y scrot
```

## Быстрый старт

```bash
cd "<project_root>"
uv sync
uv run hotscreen --help
```

## Базовые команды

Ручной скриншот с автоименем:

```bash
cd "<project_root>"
uv run hotscreen --capture --path "/root/scr"
```

Ручной скриншот с явным именем файла:

```bash
cd "<project_root>"
uv run hotscreen --capture --path "/root/scr" -o "manual.png"
```

Важно: параметр `-o/--output-file` разрешен только для ручного `--capture`.

## Логирование

- По умолчанию логирование отключено.
- `--log` включает запись в файл.
- `--log-show` включает вывод логов в терминал.
- `--log --log-show` включает и файл, и терминал.
- `--log-work-dir` без `--log` не вызывает ошибку, но выводит предупреждение.
- Fallback-директория файла лога: `/tmp/hotscreen/log`.

Примеры:

```bash
cd "<project_root>"
uv run hotscreen --log --capture --path "/root/scr"
uv run hotscreen --log-show --capture --path "/root/scr"
uv run hotscreen --log --log-show --capture --path "/root/scr"
uv run hotscreen --log --log-work-dir --capture --path "/root/scr"
```

## Требование X-сеанса

Для `--capture` и `--cron --add` обязателен активный X-сеанс (`DISPLAY`).

Если `DISPLAY` отсутствует:
- команда завершится с ошибкой;
- задача проекта будет удалена из `cron` (если существовала).

Для `--cron` и `--cron --delete` проверка `DISPLAY` не выполняется.

## Управление cron через программу

Поддерживаемые форматы расписания:

- `--add "<cron_expr>"` — прямое cron-выражение (обратная совместимость).
- `--every <minutes>` — запуск каждые N минут.
- `--daily-at HH:MM` — запуск каждый день в указанное время.
- `--weekly-at <day> HH:MM` — запуск раз в неделю.

Допустимые значения `day`: `sun`, `mon`, `tue`, `wed`, `thu`, `fri`, `sat`.

Важно:

- используйте только один формат расписания за запуск;
- параметр `--path` обязателен при добавлении/обновлении задачи;
- параметр `-o` в режиме `--cron` не используется.
- при добавлении через программу в `cron` записывается полный путь к исполняемому `hotscreen`.

Порядок поиска исполняемого файла для cron: `PATH` -> `sys.executable` -> `dist/hotscreen`.

Показать задачу проекта:

```bash
cd "<project_root>"
uv run hotscreen --cron
```

Удалить задачу проекта:

```bash
cd "<project_root>"
uv run hotscreen --cron --delete
```

### Мини-таблица интервалов

| Интервал | Cron выражение |
|---|---|
| 1 минута | `* * * * *` |
| 10 минут | `*/10 * * * *` |
| 1 час | `0 * * * *` |
| Сутки | `0 0 * * *` |
| 7 дней (еженедельно) | `0 0 * * 0` |

### Что во что конвертируется

| Ввод | Cron выражение |
|---|---|
| `--every 10` | `*/10 * * * *` |
| `--daily-at 23:30` | `30 23 * * *` |
| `--weekly-at sun 02:00` | `0 2 * * 0` |

### Рекомендуемые команды добавления (uv)

```bash
cd "<project_root>"
uv run hotscreen --cron --every 1 --path "/root/scr"
uv run hotscreen --cron --every 10 --path "/root/scr"
uv run hotscreen --cron --daily-at 01:00 --path "/root/scr"
uv run hotscreen --cron --daily-at 00:00 --path "/root/scr"
uv run hotscreen --cron --weekly-at sun 02:00 --path "/root/scr"
```

### Рекомендуемые команды добавления (бинарник)

```bash
cd "<project_root>"
./dist/hotscreen --cron --every 1 --path "/root/scr"
./dist/hotscreen --cron --every 10 --path "/root/scr"
./dist/hotscreen --cron --daily-at 01:00 --path "/root/scr"
./dist/hotscreen --cron --daily-at 00:00 --path "/root/scr"
./dist/hotscreen --cron --weekly-at sun 02:00 --path "/root/scr"
```

### Добавление/изменение задачи через программу (uv)

```bash
cd "<project_root>"
uv run hotscreen --cron --add "* * * * *" --path "/root/scr"
uv run hotscreen --cron --add "*/10 * * * *" --path "/root/scr"
uv run hotscreen --cron --add "0 * * * *" --path "/root/scr"
uv run hotscreen --cron --add "0 0 * * *" --path "/root/scr"
uv run hotscreen --cron --add "0 0 * * 0" --path "/root/scr"
```

Используйте `--add`, если нужно передать собственное cron-выражение напрямую.

### Добавление/изменение задачи через программу (бинарник)

```bash
cd "<project_root>"
./dist/hotscreen --cron --add "* * * * *" --path "/root/scr"
./dist/hotscreen --cron --add "*/10 * * * *" --path "/root/scr"
./dist/hotscreen --cron --add "0 * * * *" --path "/root/scr"
./dist/hotscreen --cron --add "0 0 * * *" --path "/root/scr"
./dist/hotscreen --cron --add "0 0 * * 0" --path "/root/scr"
```

## Управление cron вручную через командную строку

Где хранится файл cron:

- Для текущего пользователя: `/var/spool/cron/crontabs/<username>`
- Для `root`: `/var/spool/cron/crontabs/root`

Примечание: напрямую редактировать эти файлы не рекомендуется. Используйте команды `crontab`.

Показать текущие задачи:

```bash
# Текущий пользователь
crontab -l

# root
sudo crontab -l

# Конкретный пользователь
sudo -u <user> crontab -l
```

Открыть редактор cron текущего пользователя:

```bash
crontab -e
```

Примеры строк для вставки (режим через `uv`):

```cron
* * * * * /bin/sh -lc 'cd "<project_root>" && uv run hotscreen --capture --path "/root/scr"'
*/10 * * * * /bin/sh -lc 'cd "<project_root>" && uv run hotscreen --capture --path "/root/scr"'
0 * * * * /bin/sh -lc 'cd "<project_root>" && uv run hotscreen --capture --path "/root/scr"'
0 0 * * * /bin/sh -lc 'cd "<project_root>" && uv run hotscreen --capture --path "/root/scr"'
0 0 * * 0 /bin/sh -lc 'cd "<project_root>" && uv run hotscreen --capture --path "/root/scr"'
```

Примеры строк для вставки (режим через бинарник):

```cron
* * * * * /bin/sh -lc 'cd "<project_root>" && ./dist/hotscreen --capture --path "/root/scr"'
*/10 * * * * /bin/sh -lc 'cd "<project_root>" && ./dist/hotscreen --capture --path "/root/scr"'
0 * * * * /bin/sh -lc 'cd "<project_root>" && ./dist/hotscreen --capture --path "/root/scr"'
0 0 * * * /bin/sh -lc 'cd "<project_root>" && ./dist/hotscreen --capture --path "/root/scr"'
0 0 * * 0 /bin/sh -lc 'cd "<project_root>" && ./dist/hotscreen --capture --path "/root/scr"'
```

Удаление задач вручную:

```bash
# Открыть редактор и удалить нужные строки
crontab -e

# Удалить все задачи текущего пользователя
crontab -r

# Удалить только задачи hotscreen
crontab -l | grep -v "hotscreen --capture" | crontab -
```

Удаление задач проекта через приложение (предпочтительно):

```bash
cd "<project_root>"
uv run hotscreen --cron --delete

# Или через бинарник
./dist/hotscreen --cron --delete
```

## Сборка бинарника

Полная сборка:

```bash
cd "<project_root>"
./build.sh
```

Сборка без тестов:

```bash
cd "<project_root>"
./build.sh --skip-tests
```

Результат:

```bash
<project_root>/dist/hotscreen
```

## Разработка

```bash
cd "<project_root>"
uv sync --group dev
uv run ruff check .
uv run mypy src/
uv run pytest
```

## Документация

Подробный план и требования: `docs/INFO.md`.

## Автор

valderan
