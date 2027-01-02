#!/usr/bin/env bash

#MISE description="Run the browser tests, on an instance that is made for them and deleted after"
#USAGE flag "--instance <instance>" help="Test this one instead. It has to be up, and what the tests make stays in it"
#USAGE complete "instance" run="ls .build-cache/run"
#USAGE flag "--headed" help="Show the browser"
#USAGE flag "-k --filter <filter>" help="Only the tests that match, as for pytest -k"

set -euo pipefail

source tasks/run/_common.sh

if [[ -n "${usage_instance:-}" ]]; then
  instance="$(instance_name "$usage_instance")"
else
  # Each run has one of its own, so that several can go on at once.
  instance="itests-$$"
fi

# What is left of a run that failed.
results=".build-cache/test/itests/$instance"
rm -rf "$results"

bash tasks/_resources/test/browser.sh

# Stop the instance that we started, and delete it. If something failed, its logs stay.
remove_our_instance() {
  local status=$?
  kill "$server" 2>/dev/null || true
  wait "$server" 2>/dev/null || true
  if [[ "$status" -ne 0 ]]; then
    mkdir -p "$results"
    cp "$RUN_ROOT/$instance"/*.log "$results" 2>/dev/null || true
  fi
  rm -rf "${RUN_ROOT:?}/${instance:?}"
}

if [[ -z "${usage_instance:-}" ]]; then
  # A key that is only for this.
  key="$(bash tasks/generate-web-push-key.sh)"
  # With the codes, Google and Apple, and notifications on, as there is more to go wrong with them.
  export "${key?}"
  usage_instance="$instance" usage_email_verification_strategy=verify \
    usage_auth_provider=local-google-apple usage_notifications=push usage_agent_host="${ITESTS_AGENT_HOST:-}" \
    bash tasks/run/srv.sh </dev/null &
  server=$!
  trap remove_our_instance EXIT
  # It writes this address last, once everything answers. If something does not, it says so and quits.
  while [[ ! -f "$RUN_ROOT/$instance/redis.url" ]]; do
    if ! kill -0 "$server" 2>/dev/null; then exit 1; fi
    sleep 1
  done
fi

WEBUI_URL="$(webui_url "$instance")"
export WEBUI_URL
ITEST_EMAIL_VERIFICATION_STRATEGY="$(cat "$RUN_ROOT/$instance/email-verification-strategy")"
export ITEST_EMAIL_VERIFICATION_STRATEGY
ITEST_AUTH_PROVIDER="$(cat "$RUN_ROOT/$instance/auth-provider")"
export ITEST_AUTH_PROVIDER
ITEST_NOTIFICATIONS="$(cat "$RUN_ROOT/$instance/notifications")"
export ITEST_NOTIFICATIONS
ITEST_AGENT_HOST="$(cat "$RUN_ROOT/$instance/agent-host")"
export ITEST_AGENT_HOST
ITEST_POSTGRES_URL="$(cat "$RUN_ROOT/$instance/postgres.url")"
export ITEST_POSTGRES_URL
ITEST_REDIS_URL="$(cat "$RUN_ROOT/$instance/redis.url")"
export ITEST_REDIS_URL
export ITEST_INSTANCE="$instance"

options=("--output=$results/pages")
if [[ "${usage_headed:-false}" == "true" ]]; then options+=(--headed); fi
if [[ -n "${usage_filter:-}" ]]; then options+=(-k "$usage_filter"); fi

log info "Testing instance $instance at $WEBUI_URL"
if ! pytest -c tasks/_resources/test/itests.pytest.ini --rootdir . "${options[@]}" "itests/${ITESTS:-webui}"; then
  log error "The browser tests failed. What there is to look at is in $results"
  exit 1
fi
