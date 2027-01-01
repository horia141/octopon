#!/usr/bin/env bash

#MISE description="Open the desktop app on an instance that runs, until you quit it"
#USAGE flag "--instance <instance>" help="Which instance (dev if you give none)"
#USAGE complete "instance" run="ls .build-cache/run"

set -euo pipefail

source tasks/run/_common.sh

instance="$(instance_name "${usage_instance:-}")"
# What it is built for, as there is no other way for it to know.
HOSTED_GLOBAL_WEBUI_URL="$(webui_url "$instance")"
export HOSTED_GLOBAL_WEBUI_URL
# Where it keeps who is signed in, with the rest that the instance has.
export USER_DATA_FOLDER="$PWD/$RUN_ROOT/$instance/desktop"

log info "Building the desktop app"
cd src/desktop
pnpm exec vite build --logLevel warn
pnpm exec vite build --logLevel warn --mode main
pnpm exec vite build --logLevel warn --mode preload

log info "Opening the desktop app on instance $instance, at $HOSTED_GLOBAL_WEBUI_URL"
exec pnpm exec electron .
