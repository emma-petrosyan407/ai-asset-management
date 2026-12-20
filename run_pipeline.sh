#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

python src/generate_data.py
python src/build_analytics.py
python src/experiment_design.py
python src/financial_model.py

echo "FULL ANALYTICAL PIPELINE: SUCCESS"
