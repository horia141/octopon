#!/usr/bin/env bash

#MISE description="Open the mobile app on an instance that runs, in a simulator or an emulator"
#USAGE flag "--instance <instance>" help="Which instance (dev if you give none)"
#USAGE complete "instance" run="ls .build-cache/run"
#USAGE flag "--platform <platform>" required=#true help="For iPhones and iPads, which takes Xcode and CocoaPods, or for Android, which takes Android Studio" {
#USAGE   choices "ios" "android"
#USAGE }
#USAGE flag "--hosted-global-webui-url <url>" help="Opens the instance there: a tunnel to its web UI. A phone of your own needs one, and so do Google and Apple on iPhones and iPads, which take https"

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
export HOSTED_GLOBAL_WEBUI_URL="${usage_hosted_global_webui_url:-${url/127.0.0.1/$host}}"

# An iPhone comes back from Google at an address that the app has to have from the start. It is made
# from the client that the web UI says it is, with its parts the other way around.
if [[ "$platform" == ios ]]; then
  google_url_scheme="$(node -e '
    const { existsSync, readFileSync } = require("node:fs");
    const { parseEnv } = require("node:util");
    const read = (file) => (existsSync(file) ? parseEnv(readFileSync(file, "utf8")) : {});
    const { GOOGLE_IOS_CLIENT_ID } = {
      ...read("src/webui/Config.project"),
      ...process.env,
      ...read("src/webui/Config.project.secret"),
    };
    console.log(GOOGLE_IOS_CLIENT_ID.split(".").reverse().join("."));
  ')"
  echo "GOOGLE_IOS_URL_SCHEME = $google_url_scheme" >src/mobile/ios/App/App/App.local.xcconfig
fi

# Without it, the app on Android has no notifications, and says so to the web UI.
if [[ -f secrets/google-services.json ]]; then
  cp secrets/google-services.json src/mobile/android/app/google-services.json
else
  rm -f src/mobile/android/app/google-services.json
fi

# CocoaPods fails without a UTF-8 locale.
export LANG="${LANG:-en_US.UTF-8}"
export LC_ALL="${LC_ALL:-en_US.UTF-8}"

log info "Building the mobile app"
cd src/mobile
pnpm exec vite build --logLevel warn
pnpm exec cap sync "$platform"

log info "Opening the mobile app on instance $instance, at $HOSTED_GLOBAL_WEBUI_URL"
exec pnpm exec cap run "$platform"
