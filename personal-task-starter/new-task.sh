#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "Usage: $0 <task-name>" >&2
  exit 1
fi

TASK_NAME="$1"
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TEMPLATE_DIR="$(cd "$(dirname "$0")/task-template" && pwd)"
TARGET_DIR="$REPO_ROOT/tasks/$TASK_NAME"

if [[ -e "$TARGET_DIR" ]]; then
  echo "Task already exists: $TARGET_DIR" >&2
  exit 1
fi

mkdir -p "$REPO_ROOT/tasks"
cp -a "$TEMPLATE_DIR" "$TARGET_DIR"

echo "Created task at: $TARGET_DIR"
echo
echo "Next steps:"
echo "  1. Write specs/$TASK_NAME.md (Step 2a)"
echo "  2. Edit tasks/$TASK_NAME/instruction.md and environment/"
echo "  3. Run: python3 scripts/tb3_doctor.py"
