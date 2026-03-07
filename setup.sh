#!/usr/bin/env bash
# AutoStat setup script
# Run once from the project root: bash setup.sh
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "==> Checking Python version..."
PYTHON=$(command -v python3.11 || command -v python3.10 || command -v python3)
PY_VERSION=$("$PYTHON" -c "import sys; print(sys.version_info.minor)")

if [ "$PY_VERSION" -lt 10 ]; then
  echo ""
  echo "  Warning: Python 3.9 detected. ultralytics (YOLO) works best on 3.10+."
  echo "  To install a newer Python: brew install python@3.11"
  echo "  Then re-run: bash setup.sh"
  echo ""
  read -p "  Continue anyway with Python 3.9? [y/N] " -n 1 -r
  echo
  if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    exit 1
  fi
fi

echo "==> Using $($PYTHON --version)"

# ── Backend virtual environment ───────────────────────────────────────────────
if [ ! -d ".venv" ]; then
  echo "==> Creating virtual environment at .venv ..."
  "$PYTHON" -m venv .venv
else
  echo "==> Virtual environment already exists, skipping creation."
fi

echo "==> Activating .venv ..."
source .venv/bin/activate

echo "==> Installing Python dependencies ..."
pip install --upgrade pip --quiet
pip install fastapi "uvicorn[standard]" opencv-python ultralytics python-multipart \
  numpy pandas matplotlib plotly tqdm requests

echo ""
echo "==> Backend ready!"
echo ""

# ── Frontend ──────────────────────────────────────────────────────────────────
if command -v node &>/dev/null; then
  echo "==> Node $(node --version) found. Installing frontend dependencies ..."
  cd frontend/web
  npm install --silent
  cd "$SCRIPT_DIR"
  echo "==> Frontend ready!"
else
  echo "==> Node.js not found — skipping frontend setup."
  echo "    Install it from https://nodejs.org (LTS) then run:"
  echo "    cd frontend/web && npm install"
fi

echo ""
echo "=============================="
echo " Setup complete!"
echo "=============================="
echo ""
echo "To start the backend:"
echo "  source .venv/bin/activate"
echo "  bash run.sh"
echo ""
if command -v node &>/dev/null; then
  echo "To start the frontend (separate terminal):"
  echo "  cd frontend/web && npm run dev"
  echo "  Then open http://localhost:3000"
fi
