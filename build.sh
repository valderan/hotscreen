#!/usr/bin/env bash

set -euo pipefail

RUN_TESTS=1

if [[ "${1:-}" == "--skip-tests" ]]; then
  RUN_TESTS=0
fi

echo "[1/5] Установка зависимостей"
uv sync --group dev

echo "[2/5] Проверка стиля"
uv run ruff check .

echo "[3/5] Проверка типов"
uv run mypy src/

if [[ "$RUN_TESTS" -eq 1 ]]; then
  echo "[4/5] Запуск тестов"
  set +e
  uv run pytest
  PYTEST_EXIT_CODE=$?
  set -e

  if [[ "$PYTEST_EXIT_CODE" -eq 5 ]]; then
    echo "Предупреждение: тесты не найдены, продолжаем сборку"
  elif [[ "$PYTEST_EXIT_CODE" -ne 0 ]]; then
    echo "Ошибка: тесты завершились с кодом $PYTEST_EXIT_CODE"
    exit "$PYTEST_EXIT_CODE"
  fi
else
  echo "[4/5] Тесты пропущены (--skip-tests)"
fi

echo "[5/5] Сборка бинарника"
uv run pyinstaller --onefile -n hotscreen --paths src --specpath build src/screenshot_app/main.py

echo "Готово: dist/hotscreen"
