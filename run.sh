#!/usr/bin/env bash
# Run the AutoStat API server from the project root.
# Usage: bash run.sh
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
PYTHONPATH="$SCRIPT_DIR" uvicorn backend.api.main:app --reload --host 0.0.0.0 --port 8000
