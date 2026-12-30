#!/usr/bin/env bash

#MISE description="Run the linters, type checkers and convention checks (not the tests: see test)"
#MISE depends=["lint:black", "lint:ruff", "lint:pyflakes", "lint:mypy", "lint:bandit", "lint:pydocstyle", "lint:toml", "lint:yaml", "lint:markdown", "lint:shell", "lint:conventions"]

set -euo pipefail
