#!/usr/bin/env bash

# Type check every Python file, tests too. The packages share their top folders, such as
# `octopon`, so mypy has to be told where each one starts.

set -euo pipefail

source tasks/_common.sh

MYPYPATH="$({ python_packages; echo tasks/_resources/check/conventions; } | paste -sd: -)"
export MYPYPATH

bash tasks/_resources/check/lint/over.sh '*.py' -- \
  mypy --config-file=tasks/_resources/check/lint/mypy --cache-dir=.build-cache/mypy
