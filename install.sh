#!/bin/bash
# Установка навыков для группы Orzu Medical (macOS, Linux). Запуск: bash install.sh
set -e
SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.claude/skills"
mkdir -p "$DEST"
# Каждый навык ставится заново целиком: старая папка удаляется, чтобы в ней не остались
# файлы прежней версии или одноимённого навыка из другого набора.
for dir in "$SRC"/skills/*/; do
  name="$(basename "$dir")"
  rm -rf "${DEST:?}/$name"
  cp -R "$SRC/skills/$name" "$DEST/"
done
echo ""
echo "Готово. Установлены навыки: $(ls "$SRC/skills" | tr '\n' ' ')"
echo "Перезапустите Claude Code и наберите /airl-context"
