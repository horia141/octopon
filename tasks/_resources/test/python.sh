#!/usr/bin/env bash

# Run the unit tests of Python packages, with coverage: python.sh <folder>...

set -euo pipefail

mkdir -p .build-cache/test/coverage/python
pytest -c tasks/_resources/test/pytest.ini --rootdir . -n auto \
  "${@/#/--cov=}" --cov-config=tasks/_resources/test/coveragerc \
  --cov-report=term-missing:skip-covered --cov-report=html \
  "$@"
