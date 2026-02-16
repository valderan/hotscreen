# hotscreen

`hotscreen` is a Linux utility that takes screenshots using `scrot`,
manages a `cron` job, and compiles into a single binary file.

## Features
- Manual screenshot creation.
- Saving files in the format `<H_M_S_MMDDYYYY>.png`.
- Custom filename via `-o` in manual mode.
- Adding, updating, viewing, and deleting project cron jobs.
- Guarantee of a single project cron job (no duplicates).
- Optional logging: to file, to console, or both simultaneously.

## Requirements
- Linux
- Python `3.13+`
- `uv`
- `scrot`

Installing `scrot`:

```bash
sudo apt-get update
sudo apt-get install -y scrot
```

## Quick Start

```bash
cd "<project_root>"
uv sync
uv run hotscreen --help
```

## Basic Commands

Manual screenshot with auto-naming:

```bash
cd "<project_root>"
uv run hotscreen --capture --path "/root/scr"
```

Manual screenshot with explicit filename:

```bash
cd "<project_root>"
uv run hotscreen --capture --path "/root/scr" -o "manual.png"
```

Important: The `-o/--output-file` parameter is only allowed for manual `--capture`.

## Logging

- By default, logging is disabled.
- `--log` enables writing to file.
- `--log-show` enables log output to terminal.
- `--log --log-show` enables both file and terminal.
- `--log-work-dir` without `--log` does not cause an error but shows a warning.
- Fallback log file directory: `/tmp/hotscreen/log`.

Examples:

```bash
cd "<project_root>"
uv run hotscreen --log --capture --path "/root/scr"
uv run hotscreen --log-show --capture --path "/root/scr"
uv run hotscreen --log --log-show --capture --path "/root/scr"
uv run hotscreen --log --log-work-dir --capture --path "/root/scr"
```

## X-session requirement

For `--capture` and `--cron --add`, an active X-session (`DISPLAY`) is mandatory.

If `DISPLAY` is absent:
- the command will terminate with an error;
- the project job will be removed from `cron` (if existed).

For `--cron` and `--cron --delete`, `DISPLAY` check is not performed.

## Cron management through the program

Supported schedule formats:

- `--add "<cron_expr>"` — direct cron expression (backward compatibility).
- `--every <minutes>` — runs every N minutes.
- `--daily-at HH:MM` — runs daily at specified time.
- `--weekly-at <day> HH:MM` — runs weekly.

Valid `day` values: `sun`, `mon`, `tue`, `wed`, `thu`, `fri`, `sat`.

Important:

- use only one schedule format per run;
- the `--path` parameter is mandatory when adding/updating a job;
- the `-o` parameter is not used in `--cron` mode.
- when adding via the program to `cron`, the full path to the executable `hotscreen` is recorded.

Executable lookup order for cron: `PATH` -> `sys.executable` -> `dist/hotscreen`.

Show project job:

```bash
cd "<project_root>"
uv run hotscreen --cron
```

Delete project job:

```bash
cd "<project_root>"
uv run hotscreen --cron --delete
```

### Interval quick reference table

| Interval | Cron expression |
|---|---|
| 1 minute | `* * * * *` |
| 10 minutes | `*/10 * * * *` |
| 1 hour | `0 * * * *` |
| Day | `0 0 * * *` |
| 7 days (weekly) | `0 0 * * 0` |

### What converts to what

| Input | Cron expression |
|---|---|
| `--every 10` | `*/10 * * * *` |
| `--daily-at 23:30` | `30 23 * * *` |
| `--weekly-at sun 02:00` | `0 2 * * 0` |

### Recommended addition commands (uv)

```bash
cd "<project_root>"
uv run hotscreen --cron --every 1 --path "/root/scr"
uv run hotscreen --cron --every 10 --path "/root/scr"
uv run hotscreen --cron --daily-at 01:00 --path "/root/scr"
uv run hotscreen --cron --daily-at 00:00 --path "/root/scr"
uv run hotscreen --cron --weekly-at sun 02:00 --path "/root/scr"
```

### Recommended addition commands (binary)

```bash
cd "<project_root>"
./dist/hotscreen --cron --every 1 --path "/root/scr"
./dist/hotscreen --cron --every 10 --path "/root/scr"
./dist/hotscreen --cron --daily-at 01:00 --path "/root/scr"
./dist/hotscreen --cron --daily-at 00:00 --path "/root/scr"
./dist/hotscreen --cron --weekly-at sun 02:00 --path "/root/scr"
```

### Adding/modifying jobs through the program (uv)

```bash
cd "<project_root>"
uv run hotscreen --cron --add "* * * * *" --path "/root/scr"
uv run hotscreen --cron --add "*/10 * * * *" --path "/root/scr"
uv run hotscreen --cron --add "0 * * * *" --path "/root/scr"
uv run hotscreen --cron --add "0 0 * * *" --path "/root/scr"
uv run hotscreen --cron --add "0 0 * * 0" --path "/root/scr"
```

Use `--add` if you need to pass a custom cron expression directly.

### Adding/modifying jobs through the program (binary)

```bash
cd "<project_root>"
./dist/hotscreen --cron --add "* * * * *" --path "/root/scr"
./dist/hotscreen --cron --add "*/10 * * * *" --path "/root/scr"
./dist/hotscreen --cron --add "0 * * * *" --path "/root/scr"
./dist/hotscreen --cron --add "0 0 * * *" --path "/root/scr"
./dist/hotscreen --cron --add "0 0 * * 0" --path "/root/scr"
```

## Manual cron management via command line

Where cron file is stored:

- For current user: `/var/spool/cron/crontabs/<username>`
- For `root`: `/var/spool/cron/crontabs/root`

Note: directly editing these files is not recommended. Use `crontab` commands.

Show current jobs:

```bash
# Current user
crontab -l

# root
sudo crontab -l

# Specific user
sudo -u <user> crontab -l
```

Open editor for current user's cron:

```bash
crontab -e
```

Sample lines to insert (using `uv` mode):

```cron
* * * * * /bin/sh -lc 'cd "<project_root>" && uv run hotscreen --capture --path "/root/scr"'
*/10 * * * * /bin/sh -lc 'cd "<project_root>" && uv run hotscreen --capture --path "/root/scr"'
0 * * * * /bin/sh -lc 'cd "<project_root>" && uv run hotscreen --capture --path "/root/scr"'
0 0 * * * /bin/sh -lc 'cd "<project_root>" && uv run hotscreen --capture --path "/root/scr"'
0 0 * * 0 /bin/sh -lc 'cd "<project_root>" && uv run hotscreen --capture --path "/root/scr"'
```

Sample lines to insert (using binary mode):

```cron
* * * * * /bin/sh -lc 'cd "<project_root>" && ./dist/hotscreen --capture --path "/root/scr"'
*/10 * * * * /bin/sh -lc 'cd "<project_root>" && ./dist/hotscreen --capture --path "/root/scr"'
0 * * * * /bin/sh -lc 'cd "<project_root>" && ./dist/hotscreen --capture --path "/root/scr"'
0 0 * * * /bin/sh -lc 'cd "<project_root>" && ./dist/hotscreen --capture --path "/root/scr"'
0 0 * * 0 /bin/sh -lc 'cd "<project_root>" && ./dist/hotscreen --capture --path "/root/scr"'
```

Deleting jobs manually:

```bash
# Open editor and delete needed lines
crontab -e

# Delete all jobs for current user
crontab -r

# Delete only hotscreen jobs
crontab -l | grep -v "hotscreen --capture" | crontab -
```

Deleting project jobs through application (preferred):

```bash
cd "<project_root>"
uv run hotscreen --cron --delete

# Or using binary
./dist/hotscreen --cron --delete
```

## Building binary

Full build:

```bash
cd "<project_root>"
./build.sh
```

Build without tests:

```bash
cd "<project_root>"
./build.sh --skip-tests
```

Result:

```bash
<project_root>/dist/hotscreen
```

## Development

```bash
cd "<project_root>"
uv sync --group dev
uv run ruff check .
uv run mypy src/
uv run pytest
```

## Documentation

Detailed plan and requirements: `docs/INFO.md`.

## Author

valderan