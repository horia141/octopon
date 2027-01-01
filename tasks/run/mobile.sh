#!/usr/bin/env bash

#MISE description="Open the mobile app on an instance that runs, in a simulator or an emulator"
#USAGE flag "--instance <instance>" help="Which instance (dev if you give none)"
#USAGE complete "instance" run="ls .build-cache/run"
#USAGE flag "--platform <platform>" required=#true help="For iPhones and iPads, which takes Xcode and CocoaPods, or for Android, which takes Android Studio" {
#USAGE   choices "ios" "android"
#USAGE }

set -euo pipefail

source tasks/run/_common.sh

platform="${usage_platform:?}"
instance="$(instance_name "${usage_instance:-}")"
url="$(webui_url "$instance")"

# What each calls the machine that it runs on.
case "$platform" in
ios) host=localhost ;;
android) host=10.0.2.2 ;;
esac
# What it is built for, as there is no other way for it to know.
export HOSTED_GLOBAL_WEBUI_URL="${url/127.0.0.1/$host}"

# CocoaPods fails without a UTF-8 locale.
export LANG="${LANG:-en_US.UTF-8}"
export LC_ALL="${LC_ALL:-en_US.UTF-8}"

log info "Building the mobile app"
cd src/mobile
pnpm exec vite build --logLevel warn
pnpm exec cap sync "$platform"

log info "Opening the mobile app on instance $instance, at $HOSTED_GLOBAL_WEBUI_URL"
exec pnpm exec cap run "$platform"
