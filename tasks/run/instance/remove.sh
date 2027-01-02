#!/usr/bin/env bash

#MISE description="Delete an instance, with its data and logs"
#MISE confirm={message="This deletes the instance, and everything in its Postgres and Redis, and the source of its apps. Go on?", default="no"}
#USAGE arg "<instance>" help="Which instance"
#USAGE complete "instance" run="ls .build-cache/run"

set -euo pipefail

source tasks/run/_common.sh

instance="$(instance_name "${usage_instance:?}")"

if [[ ! -d "$RUN_ROOT/$instance" ]]; then
  log error "There is no instance $instance"
  exit 1
fi
require_stopped "$instance"

rm -rf "${RUN_ROOT:?}/${instance:?}"
log info "Deleted instance $instance"
