#!/usr/bin/env bash
set -euo pipefail
export REACTOR_HOME="${REACTOR_HOME:-/app/reactor}"
export PYTHONPATH="${REACTOR_HOME}:${PYTHONPATH:-}"
exec python3 -m reactorctl "$@"
