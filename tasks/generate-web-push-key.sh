#!/usr/bin/env bash

#MISE description="Make a key to send notifications with, as a line for the Config.project.secret of src/webapi/srv"

set -euo pipefail

python - <<'PYTHON'
from octopon.core.notifications.impl.web_push_key import WebPushKey

print(f"WEB_PUSH_PRIVATE_KEY={WebPushKey.generate().private_key_base64url}")
PYTHON
