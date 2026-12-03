#!/usr/bin/env sh
set -eu

PYTHON="${PYTHON:-}"
if [ -z "$PYTHON" ]; then
  if command -v python3 >/dev/null 2>&1; then
    PYTHON=python3
  else
    PYTHON=python
  fi
fi

mkdir -p results

PYTHONPATH=. "$PYTHON" -m unittest discover -s tests -v > results/unittest.log 2>&1
cat results/unittest.log

PYTHONPATH=. "$PYTHON" apps/pydb_info.py > results/pydb_info.log 2>&1
cat results/pydb_info.log

printf 'Verification finished. Logs are in results/.\n'
