#!/bin/bash
echo "========================================================"
echo "  Launching Google Merchandise Store Dashboard"
echo "  Direct Website: http://localhost:8501"
echo "========================================================"
cd "$(dirname "$0")"

if [ -f ".venv/bin/python" ]; then
    .venv/bin/python run.py
elif command -v python3 &>/dev/null; then
    python3 run.py
else
    python run.py
fi
