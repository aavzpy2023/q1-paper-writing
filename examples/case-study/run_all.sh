#!/usr/bin/env bash
# Runs every step in order. With uv: uv run --no-project --with-requirements requirements.txt bash run_all.sh
set -euo pipefail
cd "$(dirname "$0")/scripts"
for step in 01_prepare 02_cv 03_stats 04_domain 05_cost 06_figures; do
  echo "== $step"
  python "$step.py"
done
