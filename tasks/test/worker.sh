#!/usr/bin/env bash

#MISE description="Build the container that agents work in, and have one that pretends work in it"
#USAGE flag "--instance <instance>" help="Test this one instead. It has to be up, with --agent-host docker"
#USAGE complete "instance" run="ls .build-cache/run"

set -euo pipefail

# With the browser, as everything from a page to the container and back has to work.
ITESTS=worker ITESTS_AGENT_HOST=docker bash tasks/test/int.sh
