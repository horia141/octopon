#!/usr/bin/env bash

# Type check the Python files of a folder, tests too: mypy.sh <folder>
# The packages share their top folders, such as `octopon`, so mypy has to be told where each one
# starts.

set -euo pipefail

source tasks/_common.sh

MYPYPATH="$({ python_packages; echo tasks/_resources/check/conventions; } | paste -sd: -)"
export MYPYPATH

# Several of these run at once, so each has a cache of its own.
bash tasks/_resources/check/lint/over.sh "$1/*.py" -- \
  mypy --config-file=tasks/_resources/check/lint/mypy --cache-dir=".build-cache/mypy/$1"
