# INFO: план и требования проекта hotscreen

## Назначение
`hotscreen` — CLI-приложение на Python 3.13+ для Linux Mint, которое:
- запускает `scrot`;
- сохраняет скриншот в `<path>/<H_M_S_MMDDYYYY>.png`;
- может использовать имя файла из `-o` в ручном режиме;
- управляет cron-задачей проекта.

## Ключевые правила
- Менеджер зависимостей и запуск: только `uv`.
- Документация, комментарии и общение: только на русском языке.
- Если в файле нужен автор, используется `valderan`.
- В `crontab` должна быть только одна задача проекта.

## Актуальные команды

### Ручной запуск
```bash
cd "<project_root>"
uv run hotscreen --capture --path "/root/scr"
uv run hotscreen --capture --path "/root/scr" -o "manual.png"
```

### Cron через программу
```bash
cd "<project_root>"
uv run hotscreen --cron --add "* * * * *" --path "/root/scr"
uv run hotscreen --cron
uv run hotscreen --cron --delete
```

`-o/--output-file` не используется в режиме `--cron`.

Поддерживаются форматы расписания:

- `--add "<cron_expr>"` — прямое cron-выражение.
- `--every <minutes>` — запуск каждые N минут.
- `--daily-at HH:MM` — запуск каждый день в указанное время.
- `--weekly-at <day> HH:MM` — запуск раз в неделю.

Допустимые значения `day`: `sun`, `mon`, `tue`, `wed`, `thu`, `fri`, `sat`.

При добавлении задачи через программу в `crontab` сохраняется команда с полным
путем к исполняемому файлу `hotscreen`.

Порядок поиска исполняемого файла: `PATH` -> `sys.executable` -> `dist/hotscreen`.

## Логирование
- По умолчанию отключено.
- `--log` включает запись в файл.
- `--log-show` включает вывод в терминал.
- `--log --log-show` включает файл и терминал одновременно.
- `--log-work-dir` без `--log` выводит предупреждение и не завершает приложение.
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
- Для `--capture` и `--cron --add` необходим `DISPLAY`.
- При отсутствии `DISPLAY`:
  - операция завершается ошибкой;
  - задача проекта в cron удаляется (если существует).
- Для `--cron` и `--cron --delete` проверка `DISPLAY` не выполняется.

## Формат расписания
- Основной формат: 5-польное cron-выражение.
- Поддерживаются как новые параметры (`--every`, `--daily-at`, `--weekly-at`),
  так и прямой режим `--add` для совместимости.

## Мини-таблица интервалов

| Интервал | Cron выражение |
|---|---|
| 1 минута | `* * * * *` |
| 10 минут | `*/10 * * * *` |
| 1 час | `0 * * * *` |
| Сутки | `0 0 * * *` |
| 7 дней (еженедельно) | `0 0 * * 0` |

## Что во что конвертируется

| Ввод | Cron выражение |
|---|---|
| `--every 10` | `*/10 * * * *` |
| `--daily-at 23:30` | `30 23 * * *` |
| `--weekly-at sun 02:00` | `0 2 * * 0` |

## Примеры добавления задачи через программу (uv)

```bash
cd "<project_root>"
uv run hotscreen --cron --every 1 --path "/root/scr"
uv run hotscreen --cron --every 10 --path "/root/scr"
uv run hotscreen --cron --daily-at 01:00 --path "/root/scr"
uv run hotscreen --cron --daily-at 00:00 --path "/root/scr"
uv run hotscreen --cron --weekly-at sun 02:00 --path "/root/scr"

# Совместимость с прямым cron-выражением
uv run hotscreen --cron --add "* * * * *" --path "/root/scr"
uv run hotscreen --cron --add "*/10 * * * *" --path "/root/scr"
uv run hotscreen --cron --add "0 * * * *" --path "/root/scr"
uv run hotscreen --cron --add "0 0 * * *" --path "/root/scr"
uv run hotscreen --cron --add "0 0 * * 0" --path "/root/scr"
```

## Примеры добавления задачи через бинарник

```bash
cd "<project_root>"
./dist/hotscreen --cron --every 1 --path "/root/scr"
./dist/hotscreen --cron --every 10 --path "/root/scr"
./dist/hotscreen --cron --daily-at 01:00 --path "/root/scr"
./dist/hotscreen --cron --daily-at 00:00 --path "/root/scr"
./dist/hotscreen --cron --weekly-at sun 02:00 --path "/root/scr"

# Совместимость с прямым cron-выражением
./dist/hotscreen --cron --add "* * * * *" --path "/root/scr"
./dist/hotscreen --cron --add "*/10 * * * *" --path "/root/scr"
./dist/hotscreen --cron --add "0 * * * *" --path "/root/scr"
./dist/hotscreen --cron --add "0 0 * * *" --path "/root/scr"
./dist/hotscreen --cron --add "0 0 * * 0" --path "/root/scr"
```

## Примеры ручного управления через crontab

Открыть редактор:

```bash
crontab -e
```

Строки для режима `uv`:

```cron
* * * * * /bin/sh -lc 'cd "<project_root>" && uv run hotscreen --capture --path "/root/scr"'
*/10 * * * * /bin/sh -lc 'cd "<project_root>" && uv run hotscreen --capture --path "/root/scr"'
0 * * * * /bin/sh -lc 'cd "<project_root>" && uv run hotscreen --capture --path "/root/scr"'
0 0 * * * /bin/sh -lc 'cd "<project_root>" && uv run hotscreen --capture --path "/root/scr"'
0 0 * * 0 /bin/sh -lc 'cd "<project_root>" && uv run hotscreen --capture --path "/root/scr"'
```

Строки для режима бинарника:

```cron
* * * * * /bin/sh -lc 'cd "<project_root>" && ./dist/hotscreen --capture --path "/root/scr"'
*/10 * * * * /bin/sh -lc 'cd "<project_root>" && ./dist/hotscreen --capture --path "/root/scr"'
0 * * * * /bin/sh -lc 'cd "<project_root>" && ./dist/hotscreen --capture --path "/root/scr"'
0 0 * * * /bin/sh -lc 'cd "<project_root>" && ./dist/hotscreen --capture --path "/root/scr"'
0 0 * * 0 /bin/sh -lc 'cd "<project_root>" && ./dist/hotscreen --capture --path "/root/scr"'
```

## Логика cron

### `--cron --add <time> --path <dir>`
1. Прочитать текущий `crontab -l`.
2. Удалить старый блок проекта по маркерам.
3. Добавить новый блок задачи.
4. Сохранить `crontab`.

### `--cron --delete`
1. Прочитать текущий `crontab -l`.
2. Удалить блок проекта.
3. Сохранить `crontab`.

### `--cron`
1. Прочитать текущий `crontab -l`.
2. Показать только задачи проекта.

## Маркеры задачи
- `# SCREENSHOT_APP_TASK_START`
- `# SCREENSHOT_APP_TASK_END`

## Сборка

```bash
cd "<project_root>"
./build.sh
./build.sh --skip-tests
```

Артефакт: `<project_root>/dist/hotscreen`

## Команды качества

```bash
cd "<project_root>"
uv sync --group dev
uv run ruff check .
uv run mypy src/
uv run pytest
```
