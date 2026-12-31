#!/usr/bin/env bash

#MISE description="Install dependencies"
#MISE depends=["install:python", "install:node", "install:secrets"]

set -euo pipefail

mise run prepare
