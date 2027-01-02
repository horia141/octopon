#!/usr/bin/env bash

#MISE description="Run an instance of ThoughtForge, until you quit"
#USAGE flag "--instance <instance>" help="Which instance (dev if you give none)"
#USAGE complete "instance" run="ls .build-cache/run"
#USAGE flag "--clear-first" help="Delete the data of the instance first, without asking"
#USAGE flag "--email-verification-strategy <strategy>" help="Whether whoever signs up has to enter a code, which the server prints (none if you give none)" {
#USAGE   choices "none" "verify"
#USAGE }
#USAGE flag "--auth-provider <provider>" help="What people sign in with: only a password, or Google and Apple too, which needs keys (local if you give none)" {
#USAGE   choices "local" "local-google-apple"
#USAGE }
#USAGE flag "--notifications <notifications>" help="Whether people can be sent notifications on their devices, which needs a key for browsers, for Apple or for Android (noop if you give none)" {
#USAGE   choices "noop" "push"
#USAGE }
#USAGE flag "--agent <agent>" help="What changes apps: nothing, something that only pretends to, or Claude, which needs a key and works in a container (pretend if you give none)" {
#USAGE   choices "noop" "pretend" "claude"
#USAGE }
#USAGE flag "--agent-host <host>" help="Where agents work: in a plain process, or each in a container, whose image takes some minutes the first time (process if you give none, and docker with Claude)" {
#USAGE   choices "process" "docker"
#USAGE }
#USAGE flag "--hosted-global-webui-url <url>" help="Where Apple sends people back to, which only takes https: a tunnel to the web UI of the instance"

set -euo pipefail

source tasks/run/_common.sh

export EMAIL_VERIFICATION_STRATEGY="${usage_email_verification_strategy:-$EMAIL_VERIFICATION_STRATEGY}"
export AUTH_PROVIDER="${usage_auth_provider:-$AUTH_PROVIDER}"
export NOTIFICATIONS="${usage_notifications:-$NOTIFICATIONS}"
export AGENT="${usage_agent:-$AGENT}"
# Claude can run anything, so it is never on this machine itself.
export AGENT_HOST="${usage_agent_host:-$([[ "$AGENT" == "claude" ]] && echo "docker" || echo "process")}"
export HOSTED_GLOBAL_WEBUI_URL="${usage_hosted_global_webui_url:-$HOSTED_GLOBAL_WEBUI_URL}"

# The standard instance always has the same ports, which are not those of Thrive, so that both
# can run at once.
STANDARD_WEBAPI_PORT=8104
STANDARD_POSTGRES_PORT=8105
STANDARD_REDIS_PORT=8106
STANDARD_WEBUI_PORT=8107
STANDARD_LANDING_PORT=8108

if [[ "$AGENT" == "claude" ]]; then
  if [[ "$AGENT_HOST" != "docker" ]]; then
    log error "Claude only works in a container: leave out --agent-host, or say docker"
    exit 1
  fi
  if [[ -z "${ANTHROPIC_API_KEY:-}" ]] &&
    ! grep --quiet --no-messages "^ANTHROPIC_API_KEY=." src/webapi/runs/Config.project.secret; then
    log error "Claude needs a key: put ANTHROPIC_API_KEY=... in src/webapi/runs/Config.project.secret"
    exit 1
  fi
fi

# The server says itself what it is missing, and people see that it does not start. This they may not.
if [[ "$NOTIFICATIONS" == "push" && -z "${WEB_PUSH_PRIVATE_KEY:-}${APPLE_PUSH_PRIVATE_KEY:-}${FIREBASE_SERVICE_ACCOUNT:-}" ]] &&
  ! grep --quiet --no-messages --extended-regexp \
    "^(WEB_PUSH_PRIVATE_KEY|APPLE_PUSH_PRIVATE_KEY|FIREBASE_SERVICE_ACCOUNT)=." src/webapi/runs/Config.project.secret; then
  log error "What looks after runs sends notifications too: put the keys for them in src/webapi/runs/Config.project.secret, as in src/webapi/srv"
  exit 1
fi

instance="$(instance_name "${usage_instance:-}")"
wake_pm2
require_stopped "$instance"

require_docker

if [[ "$instance" == "$STANDARD_INSTANCE" ]]; then
  webapi_port=$STANDARD_WEBAPI_PORT
  postgres_port=$STANDARD_POSTGRES_PORT
  redis_port=$STANDARD_REDIS_PORT
  webui_port=$STANDARD_WEBUI_PORT
  landing_port=$STANDARD_LANDING_PORT
  for port in "$webapi_port" "$postgres_port" "$redis_port" "$webui_port" "$landing_port"; do
    if port_is_taken "$port"; then
      log error "Something else uses port $port, which instance $instance needs"
      exit 1
    fi
  done
else
  read -r webapi_port postgres_port redis_port webui_port landing_port < <(free_ports 5)
fi

if [[ "${usage_clear_first:-false}" == "true" ]]; then
  log info "Deleting the data of instance $instance"
  clear_instance "$instance"
fi

# Built each time, as it has the code of the worker in it. AGENT_IMAGE names one to use instead.
if [[ "$AGENT_HOST" == "docker" && -z "${AGENT_IMAGE:-}" ]]; then
  export AGENT_IMAGE="octopon-agent-worker:$instance"
  log info "Building $AGENT_IMAGE"
  docker build --file src/agent-worker/Dockerfile --tag "$AGENT_IMAGE" .
fi

# What the processes are started with: see pm2.config.cjs.
export WEBAPI_PORT="$webapi_port"
export POSTGRES_PORT="$postgres_port"
export REDIS_PORT="$redis_port"
export WEBUI_PORT="$webui_port"
export LANDING_PORT="$landing_port"
prepare_instance "$instance"
folder="$RUN_ROOT/$instance"
# For the browser tests, which do not see them before somebody signs up.
echo "$EMAIL_VERIFICATION_STRATEGY" >"$folder/email-verification-strategy"
echo "$AUTH_PROVIDER" >"$folder/auth-provider"
echo "$NOTIFICATIONS" >"$folder/notifications"
echo "$AGENT_HOST" >"$folder/agent-host"

log info "Starting instance $instance"
pm2 --silent start tasks/_resources/run/pm2.config.cjs

if ! {
  wait_for_postgres "$instance" &&
    wait_for Redis env REDISCLI_AUTH="$REDIS_PASSWORD" \
      docker exec --env=REDISCLI_AUTH "octopon-$instance-redis" redis-cli -e ping &&
    { [[ "$AGENT_HOST" != "docker" ]] || wait_for "the way outside" \
      docker exec "octopon-$instance-outside" test -S /sockets/outside.sock; } &&
    wait_for "the server" curl --fail --noproxy '*' "http://127.0.0.1:$webapi_port/healthz" &&
    wait_for "the web UI" curl --fail --noproxy '*' "http://127.0.0.1:$webui_port/healthz" &&
    wait_for "the landing page" curl --fail --noproxy '*' "http://127.0.0.1:$landing_port/"
}; then
  tail -n 20 "$folder"/*.log >&2
  exit 1
fi

echo "http://127.0.0.1:$webui_port" >"$folder/webui.url"
echo "http://127.0.0.1:$landing_port" >"$folder/landing.url"
echo "http://127.0.0.1:$webapi_port" >"$folder/webapi.url"
postgres_url "$postgres_port" >"$folder/postgres.url"
echo "redis://:$REDIS_PASSWORD@127.0.0.1:$redis_port" >"$folder/redis.url"

log info "The web UI is at $(cat "$folder/webui.url")"
log info "The landing page is at $(cat "$folder/landing.url")"
log info "The server is at $(cat "$folder/webapi.url"), and describes itself at /docs"
log info "Postgres is at $(cat "$folder/postgres.url")"
log info "Redis is at $(cat "$folder/redis.url")"
log info "The agent is $AGENT"
log info "Agents work in $([[ "$AGENT_HOST" == "docker" ]] && echo "containers" || echo "plain processes")"
log info "Instance $instance is up"

# What pm2 shows of all processes needs a terminal. Without one, only wait.
if [[ -t 0 && -t 1 ]]; then
  pm2 monit
else
  while is_running "$instance"; do sleep 5; done
fi
