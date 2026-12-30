#!/usr/bin/env bash

#MISE description="Stop an instance, and keep its data"
#USAGE flag "--instance <instance>" help="Which instance (dev if you give none)"
#USAGE complete "instance" run="ls .build-cache/run"

set -euo pipefail

source tasks/run/_common.sh

instance="$(instance_name "${usage_instance:-}")"

if ! is_running "$instance"; then log info "Instance $instance is not running"; fi
stop_instance "$instance"
