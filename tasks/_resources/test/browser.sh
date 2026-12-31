#!/usr/bin/env bash

# Download the browser that the browser tests use, unless it is there already.

set -euo pipefail

if ! python - <<'PYTHON'
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

with sync_playwright() as playwright:
    sys.exit(not Path(playwright.chromium.executable_path).exists())
PYTHON
then
  # Not the `playwright` of Node, which may be on the path too, and wants another version.
  python -m playwright install chromium
fi
