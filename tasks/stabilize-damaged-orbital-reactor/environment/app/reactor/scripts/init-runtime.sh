#!/usr/bin/env bash
set -euo pipefail
ROOT="/app/reactor"
mkdir -p "$ROOT/runtime" "$ROOT/logs"
cp "$ROOT/seed/damaged-state.json" "$ROOT/runtime/active-state.json"
cp "$ROOT/seed/journal-prefix.jsonl" "$ROOT/runtime/action-journal.jsonl"
: > "$ROOT/logs/console.log"
echo "runtime initialized" >> "$ROOT/logs/console.log"
