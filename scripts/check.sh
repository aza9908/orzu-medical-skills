#!/usr/bin/env bash
# One command before every commit.
#   bash scripts/check.sh
#   AIRL_SKILLS=../airl-skills bash scripts/check.sh   # also compare with a clone of airl-skills
# shellcheck is used when installed (pip install -r requirements-dev.txt).
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"

echo "== validate skills"
"$PY" scripts/validate_skills.py
echo "== copies match airl-skills (skills.lock.json) and orzu/notes"
if [ -n "${AIRL_SKILLS:-}" ]; then
  "$PY" scripts/sync_skills.py --check --src "$AIRL_SKILLS"
else
  "$PY" scripts/sync_skills.py --check
fi
echo "== all checks passed"
