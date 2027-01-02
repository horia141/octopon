#!/usr/bin/env bash

#MISE description="Delete the data of an instance"
#MISE confirm={message="This deletes everything in the Postgres and Redis of the instance, the source of its apps, and what agents did. Go on?", default="no"}
#USAGE flag "--instance <instance>" help="Which instance (dev if you give none)"
#USAGE complete "instance" run="ls .build-cache/run"

set -euo pipefail

source tasks/run/_common.sh

instance="$(instance_name "${usage_instance:-}")"
require_stopped "$instance"

clear_instance "$instance"
log info "Deleted the data of instance $instance"
