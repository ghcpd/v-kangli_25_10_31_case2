#!/usr/bin/env bash
set -euo pipefail

if [[ -f "venv/bin/activate" ]]; then
  source "venv/bin/activate"
fi

export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
pytest "$@"
