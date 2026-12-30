#!/usr/bin/env bash

#MISE description="Bring the database of an instance up to date, as its server does when it starts"
#USAGE flag "--instance <instance>" help="Which instance (dev if you give none)"
#USAGE complete "instance" run="ls .build-cache/run"

set -euo pipefail

source tasks/run/_common.sh

instance="$(instance_name "${usage_instance:-}")"
wake_pm2
require_docker

if is_running "$instance"; then
  if [[ ! -f "$RUN_ROOT/$instance/postgres.url" ]]; then
    log error "Instance $instance is still starting"
    exit 1
  fi
  export INSTANCE="$instance"
  url="$(cat "$RUN_ROOT/$instance/postgres.url")"
else
  # Only its database, and only for as long as this takes.
  POSTGRES_PORT="$(free_ports 1 | tr -d ' ')"
  export POSTGRES_PORT
  prepare_instance "$instance"
  pm2 --silent start tasks/_resources/run/pm2.config.cjs --only "octopon:$instance:postgres"
  if ! wait_for_postgres "$instance"; then
    tail -n 20 "$RUN_ROOT/$instance/postgres.log" >&2
    exit 1
  fi
  url="$(postgres_url "$POSTGRES_PORT")"
fi

log info "Migrating the database of instance $instance"
POSTGRES_DB_URL="$url" python -m octopon.webapi.main --only-migrate
