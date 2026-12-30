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

stop_instance() {
  local name
  rm -f "${RUN_ROOT:?}/${1:?}/run.pid"
  while IFS= read -r name; do
    if [[ -n "$name" ]]; then pm2 --silent delete "$name"; fi
  done < <(instance_processes "$1")
  # They stop with their processes, unless one of those was killed.
  docker rm --force "octopon-$1-postgres" "octopon-$1-redis" >/dev/null 2>&1 || true
}

# Only the data. The logs and addresses of the last run stay.
clear_instance() {
  rm -rf "${RUN_ROOT:?}/${1:?}/pgdata" "${RUN_ROOT:?}/${1:?}/redisdata"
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
