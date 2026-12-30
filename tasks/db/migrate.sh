#!/usr/bin/env bash

#MISE description="Bring the local database up to date with the migrations"
#MISE depends=["services:start"]

set -euo pipefail

config=src/core/migrations/alembic.ini

if [[ ! -f "$config" ]]; then
  echo "No migrations yet."
  exit
fi

alembic --config "$config" upgrade head
