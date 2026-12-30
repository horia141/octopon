#!/usr/bin/env bash

#MISE description="Run an instance of ThoughtForge, until you quit"
#USAGE flag "--instance <instance>" help="Which instance (dev if you give none)"
#USAGE complete "instance" run="ls .build-cache/run"
#USAGE flag "--clear-first" help="Delete the data of the instance first, without asking"

set -euo pipefail

source tasks/run/_common.sh

# The standard instance always has the same ports, which are not those of Thrive, so that both
# can run at once.
STANDARD_POSTGRES_PORT=8105
STANDARD_REDIS_PORT=8106

instance="$(instance_name "${usage_instance:-}")"
wake_pm2
require_stopped "$instance"

if ! docker info >/dev/null 2>&1; then
  log error "Postgres and Redis run in Docker, and it is not running"
  exit 1
fi

if [[ "$instance" == "$STANDARD_INSTANCE" ]]; then
  postgres_port=$STANDARD_POSTGRES_PORT
  redis_port=$STANDARD_REDIS_PORT
  for port in "$postgres_port" "$redis_port"; do
    if port_is_taken "$port"; then
      log error "Something else uses port $port, which instance $instance needs"
      exit 1
    fi
  done
else
  read -r postgres_port redis_port < <(free_ports 2)
fi

if [[ "${usage_clear_first:-false}" == "true" ]]; then
  log info "Deleting the data of instance $instance"
  clear_instance "$instance"
fi

folder="$RUN_ROOT/$instance"
mkdir -p "$folder/pgdata" "$folder/redisdata"
rm -f "${folder:?}"/*.log "${folder:?}"/*.url

# What the processes are started with: see pm2.config.cjs.
export INSTANCE="$instance"
export RUN_FOLDER="$PWD/$folder"
export POSTGRES_PORT="$postgres_port"
export REDIS_PORT="$redis_port"
# On Linux what a container writes belongs to its own user, and we could not delete it. Docker on
# macOS takes care of that itself.
CONTAINER_USER=""
if [[ "$(uname -s)" == "Linux" ]]; then CONTAINER_USER="$(id -u):$(id -g)"; fi
export CONTAINER_USER

# Before anything starts, so that a slow download does not count as a slow start.
for image in "postgres:$POSTGRES_VERSION" "redis:$REDIS_VERSION"; do
  if ! docker image inspect "$image" >/dev/null 2>&1; then
    log info "Downloading $image"
    docker pull --quiet "$image" >/dev/null
  fi
done

# Stop it when we quit, unless it was stopped already and somebody else has started it since.
echo $$ >"$folder/run.pid"
trap 'if [[ "$(cat "$folder/run.pid" 2>/dev/null)" == $$ ]]; then stop_instance "$instance"; fi' EXIT

log info "Starting instance $instance"
pm2 --silent start tasks/_resources/run/pm2.config.cjs

if ! {
  # Over TCP, as the server that sets up the database at the first start has only a socket.
  wait_for Postgres docker exec "octopon-$instance-postgres" \
    pg_isready --host=127.0.0.1 --username=octopon --dbname=octopon &&
    wait_for Redis docker exec "octopon-$instance-redis" redis-cli ping
}; then
  tail -n 20 "$folder"/*.log >&2
  exit 1
fi

echo "postgresql://octopon:secret@127.0.0.1:$postgres_port/octopon" >"$folder/postgres.url"
echo "redis://127.0.0.1:$redis_port" >"$folder/redis.url"

log info "Postgres is at $(cat "$folder/postgres.url")"
log info "Redis is at $(cat "$folder/redis.url")"
log info "Instance $instance is up"

# What pm2 shows of all processes needs a terminal. Without one, only wait.
if [[ -t 0 && -t 1 ]]; then
  pm2 monit
else
  while is_running "$instance"; do sleep 5; done
fi
