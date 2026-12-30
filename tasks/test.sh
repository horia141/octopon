#!/usr/bin/env bash

#MISE description="Run the unit tests of every package, with coverage"
#USAGE flag "--lang <lang>" default="all" help="Which tests to run" {
#USAGE   choices "all" "python" "ts"
#USAGE }

# The Python packages are tested in one pytest run and the TypeScript ones in one vitest run.
# Coverage counts every source file, whether a test imported it or not. Both fail when it is
# too low: `coveragerc` and `vitest.config.ts` say what is asked for.

set -euo pipefail

source tasks/_common.sh

lang="${usage_lang:-all}"
failed=()

if [[ "$lang" != "ts" ]]; then
  packages=()
  while IFS= read -r package; do packages+=("$package"); done < <(python_packages)
  if [[ ${#packages[@]} -eq 0 ]]; then
    echo "No Python packages to test yet."
  else
    mkdir -p .build-cache/test/coverage/python
    pytest -c tasks/_resources/test/pytest.ini --rootdir . -n auto \
      "${packages[@]/#/--cov=}" --cov-config=tasks/_resources/test/coveragerc \
      --cov-report=term-missing:skip-covered --cov-report=html \
      "${packages[@]}" || failed+=("python")
  fi
fi

if [[ "$lang" != "python" ]]; then
  packages=()
  while IFS= read -r package; do packages+=("$package"); done < <(ts_test_packages)
  if [[ ${#packages[@]} -eq 0 ]]; then
    echo "No TypeScript packages to test yet."
  else
    pnpm exec vitest run --config tasks/_resources/test/vitest.config.ts --coverage ||
      failed+=("typescript")
  fi
fi

if [[ ${#failed[@]} -gt 0 ]]; then
  echo "Unit tests failed: ${failed[*]}" >&2
  exit 1
fi
