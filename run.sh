#!/usr/bin/env bash
# Reproduce the measurement from scratch.
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  echo "== creating venv"
  python3 -m venv .venv
  ./.venv/bin/pip install -q --upgrade pip
  ./.venv/bin/pip install -q -r requirements.txt
fi

echo "== fetching data"
./.venv/bin/python fetch_data.py

echo "== measuring token counts"
./.venv/bin/python measure.py

echo "== measuring vocabulary coverage"
./.venv/bin/python probe_cov.py

echo "== tables"
./.venv/bin/python report.py
./.venv/bin/python cost.py
./.venv/bin/python explain.py
