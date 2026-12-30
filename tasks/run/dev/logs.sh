#!/usr/bin/env bash

#MISE description="Follow what a process of an instance says"
#USAGE flag "--instance <instance>" help="Which instance (dev if you give none)"
#USAGE complete "instance" run="ls .build-cache/run"
#USAGE arg "<service>" help="Which process, such as postgres"

set -euo pipefail

source tasks/run/_common.sh

instance="$(instance_name "${usage_instance:-}")"
file="$RUN_ROOT/$instance/${usage_service:?}.log"

if [[ ! -f "$file" ]]; then
  log error "Instance $instance has no $usage_service"
  exit 1
fi

tail -n 1000 -f "$file"
