#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

echo "=== 1. DATA GENERATION ==="
python src/generate_data.py

echo "=== 2. SQL ANALYTICS ==="
python src/build_analytics.py

echo "=== 3. EXPERIMENT ANALYSIS ==="
python src/experiment_design.py

echo "=== 4. FINANCIAL MODEL ==="
python src/financial_model.py

echo "=== 5. MONTE CARLO SIMULATION ==="
python src/uncertainty.py

echo "=== 6. AUTOMATED TESTS ==="
python -m unittest discover -s tests -v

echo "FULL ANALYTICAL PIPELINE: SUCCESS"
