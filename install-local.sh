#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DIST_BINARY="$PROJECT_ROOT/dist/hotscreen"
TARGET_DIR="/usr/local/bin"
TARGET_BINARY="$TARGET_DIR/hotscreen"

if [[ -t 1 ]] && [[ -z "${NO_COLOR:-}" ]]; then
  C_RESET="\033[0m"
  C_BOLD="\033[1m"
  C_BLUE="\033[34m"
  C_GREEN="\033[32m"
  C_YELLOW="\033[33m"
  C_RED="\033[31m"
else
  C_RESET=""
  C_BOLD=""
  C_BLUE=""
  C_GREEN=""
  C_YELLOW=""
  C_RED=""
fi

print_title() {
  printf "\n${C_BOLD}${C_BLUE}==> %s${C_RESET}\n" "$1"
}

print_info() {
  printf "${C_BLUE}• %s${C_RESET}\n" "$1"
}

print_warn() {
  printf "${C_YELLOW}! %s${C_RESET}\n" "$1"
}

print_error() {
  printf "${C_RED}x %s${C_RESET}\n" "$1"
}

print_ok() {
  printf "${C_GREEN}✓ %s${C_RESET}\n" "$1"
}

print_title "Установка hotscreen в /usr/local/bin"
print_info "Корень проекта: $PROJECT_ROOT"
print_info "Источник бинарника: $DIST_BINARY"
print_info "Целевая установка: $TARGET_BINARY"

if [[ ! -x "$DIST_BINARY" ]]; then
  print_warn "Бинарник не найден в dist. Запускаю сборку..."
  "$PROJECT_ROOT/build.sh" --skip-tests
else
  read -r -p "Бинарник найден. Пересобрать перед установкой? [y/N]: " REBUILD_CHOICE
  if [[ "$REBUILD_CHOICE" =~ ^[Yy]$ ]]; then
    print_info "Пересобираю проект..."
    "$PROJECT_ROOT/build.sh" --skip-tests
  else
    print_info "Использую существующий бинарник без пересборки"
  fi
fi

if [[ ! -x "$DIST_BINARY" ]]; then
  print_error "После сборки бинарник не найден: $DIST_BINARY"
  exit 1
fi

print_title "Копирование бинарника"
if [[ -w "$TARGET_DIR" ]]; then
  install -m 755 "$DIST_BINARY" "$TARGET_BINARY"
  print_ok "Установлено без sudo"
else
  if command -v sudo >/dev/null 2>&1; then
    print_warn "Нужны повышенные права для записи в $TARGET_DIR"
    sudo install -m 755 "$DIST_BINARY" "$TARGET_BINARY"
    print_ok "Установлено через sudo"
  else
    print_error "Нет прав на запись в $TARGET_DIR и sudo недоступен"
    exit 1
  fi
fi

print_title "Готово"
print_ok "Бинарник установлен: $TARGET_BINARY"
