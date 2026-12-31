#!/usr/bin/env bash

#MISE description="Build the landing page into static files, in src/landing/build/client"

# Its links lead to WEBUI_URL, which has to be set, as in
#   WEBUI_URL=https://app.example.com mise run build:landing

set -euo pipefail

cd src/landing
pnpm exec react-router build
