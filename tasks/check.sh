#!/usr/bin/env bash

#MISE description="Run the linters, type checkers and convention checks (not the tests: see test)"
#MISE depends=["root:lint", "package:**:lint"]

set -euo pipefail
