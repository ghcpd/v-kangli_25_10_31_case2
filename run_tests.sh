#!/usr/bin/env bash
set -euo pipefail
pip install -r requirements.txt >/dev/null
mkdir -p reports
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
pytest --junitxml=reports/junit.xml -q
python scripts/generate_report.py
echo "Report -> reports/test_report.txt"
cat reports/test_report.txt
