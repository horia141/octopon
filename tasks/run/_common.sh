#!/usr/bin/env bash

# What the `run:` tasks need. They source it from the root of the repository.
#
# An instance is a running copy of ThoughtForge with data of its own. pm2 runs its processes, and
# everything else it has is in a folder of its own in RUN_ROOT.

set -a
# shellcheck source=src/Config.global
source src/Config.global
# shellcheck source=/dev/null
source secrets/Config.secrets
set +a

RUN_ROOT=.build-cache/run

# The instance that you get without asking for one.
STANDARD_INSTANCE=dev

log() {
  echo "[$1] ${*:2}" >&2
}

# The name of the instance that was asked for. It becomes part of paths that get deleted, so it
# cannot be just anything.
instance_name() {
  local instance="${1:-$STANDARD_INSTANCE}"
  if ! [[ "$instance" =~ ^[a-z0-9][a-z0-9-]*$ ]]; then
    log error "An instance is named with small letters, digits and dashes, and not '$instance'"
    return 1
  fi
  echo "$instance"
}

pm2() {
  node_modules/.bin/pm2 --no-color "$@"
}

# Start pm2 itself, one of us at a time. If two do that at the same moment, one hangs forever.
wake_pm2() {
  local lock="${TMPDIR:-/tmp}/octopon-pm2.lock" attempt
  # One that is still there after a while was left behind, so go on.
  for ((attempt = 0; attempt < 10; attempt++)); do
    if mkdir "$lock" 2>/dev/null; then break; fi
    sleep 1
  done
  pm2 --silent ping >/dev/null
  rmdir "$lock" 2>/dev/null || true
}

# The processes of an instance, by their names in pm2, one on each line. pm2 has one list for
# everything on this machine, so all of ours start with `octopon:`.
instance_processes() {
  pm2 jlist --silent | node -e '
    const list = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
    const ours = list.map((one) => one.name).filter((name) => name.startsWith(process.argv[1]));
    if (ours.length > 0) console.log(ours.join("\n"));
  ' "octopon:$1:"
}

is_running() {
  [[ -n "$(instance_processes "$1")" ]]
}

require_stopped() {
  if is_running "$1"; then
    log error "Instance $1 is running. Stop it first: mise run run:stop --instance $1"
    return 1
  fi
}

# Where the web UI of an instance is, if it is up.
webui_url() {
  if ! is_running "$1" || [[ ! -f "$RUN_ROOT/$1/webui.url" ]]; then
    log error "Instance $1 is not up. Start it first: mise run run:srv --instance $1"
    return 1
  fi
  cat "$RUN_ROOT/$1/webui.url"
}

require_docker() {
  if ! docker info >/dev/null 2>&1; then
    log error "Postgres and Redis run in Docker, and it is not running"
    return 1
  fi
}

# Everything that an instance needs before its processes can start, and that it is stopped again
# when the task that called this quits.
prepare_instance() {
  local folder="${RUN_ROOT:?}/${1:?}" image
  mkdir -p "$folder/pgdata" "$folder/redisdata" "$folder/pm2"
  chmod 700 "$folder"
  rm -f "$folder"/*.log "$folder"/*.url "$folder/pm2"/*

  export INSTANCE="$1"
  export RUN_FOLDER="$PWD/$folder"
  # On Linux what a container writes belongs to its own user, and we could not delete it. Docker
  # on macOS takes care of that itself.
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

  prepare_passwords "$folder"
  cat >"$folder/redis.conf" <<END
requirepass $REDIS_PASSWORD
unixsocket /sockets/redis.sock
unixsocketperm 777
END
  # In memory, and for everybody, as Redis runs as another user than the agents.
  docker volume create --opt type=tmpfs --opt device=tmpfs --opt o=mode=1777,size=1m \
    "octopon-$1-sockets" >/dev/null

  echo $$ >"$folder/run.pid"
  trap 'stop_our_instance "$INSTANCE"' EXIT
}

# The passwords of its Postgres and Redis, which are made the first time and stay the same.
prepare_passwords() {
  local file="$1/passwords" name
  if [[ ! -f "$file" ]]; then
    for name in POSTGRES_PASSWORD REDIS_PASSWORD; do
      echo "$name=$(head -c 24 /dev/urandom | od -An -v -tx1 | tr -d ' \n')"
    done >"$file"
    chmod 600 "$file"
  fi
  # shellcheck source=/dev/null
  source "$file"
  export POSTGRES_PASSWORD REDIS_PASSWORD

  # Databases from before there were any all had the same one. This is without a server, and only once.
  if [[ -d "$1/pgdata/18" && ! -f "$1/pgdata/has-own-password" ]]; then
    docker run --rm --interactive ${CONTAINER_USER:+"--user=$CONTAINER_USER"} \
      --volume="$PWD/$1/pgdata:/var/lib/postgresql" "postgres:$POSTGRES_VERSION" \
      postgres --single -D /var/lib/postgresql/18/docker octopon \
      >/dev/null <<<"ALTER ROLE octopon PASSWORD '$POSTGRES_PASSWORD'"
  fi
  touch "$1/pgdata/has-own-password"
}

# Not if it was stopped already, and somebody else has started it since.
stop_our_instance() {
  if [[ "$(cat "$RUN_ROOT/$1/run.pid" 2>/dev/null)" == "$$" ]]; then stop_instance "$1"; fi
}

stop_instance() {
  local name
  rm -f "${RUN_ROOT:?}/${1:?}/run.pid"
  while IFS= read -r name; do
    if [[ -n "$name" ]]; then pm2 --silent delete "$name"; fi
  done < <(instance_processes "$1")
  # They stop with their processes, unless one of those was killed.
  docker rm --force "octopon-$1-postgres" "octopon-$1-redis" "octopon-$1-outside" >/dev/null 2>&1 || true
  # Agents go on without the rest, and another worker takes over from them the next time.
  while IFS= read -r name; do
    if [[ -n "$name" ]]; then docker rm --force "$name" >/dev/null 2>&1 || true; fi
  done < <(docker ps --all --format '{{.Names}}' 2>/dev/null | grep -E "^octopon-$1-run-[0-9]+-[0-9]+$")
  docker volume rm "octopon-$1-sockets" >/dev/null 2>&1 || true
}

# Only the data. The logs and addresses of the last run stay.
clear_instance() {
  local data
  for data in pgdata redisdata appsources runs; do rm -rf "${RUN_ROOT:?}/${1:?}/$data"; done
}

port_is_taken() {
  (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null
}

# As many different free ports as asked for, on one line. They are below those that the system
# gives to outgoing connections, which could otherwise take one before we do.
free_ports() {
  local ports=" " port
  while [[ "$(wc -w <<<"$ports")" -lt "$1" ]]; do
    port=$((RANDOM % 12768 + 20000))
    if [[ "$ports" != *" $port "* ]] && ! port_is_taken "$port"; then ports+="$port "; fi
  done
  echo "$ports"
}

# Tries something once a second, until it works or a minute has passed.
wait_for() {
  local what="$1" attempt
  shift
  log info "Waiting for $what"
  for ((attempt = 0; attempt < 60; attempt++)); do
    if "$@" >/dev/null 2>&1; then return; fi
    sleep 1
  done
  log error "$what did not start within a minute"
  return 1
}

# Over TCP, as the server that sets up the database at the first start has only a socket.
wait_for_postgres() {
  wait_for Postgres docker exec "octopon-$1-postgres" \
    pg_isready --host=127.0.0.1 --username=octopon --dbname=octopon
}

# Where the database is, by its port.
postgres_url() {
  echo "postgresql://octopon:$POSTGRES_PASSWORD@127.0.0.1:$1/octopon"
}
