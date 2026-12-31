#!/usr/bin/env bash

#MISE description="Generate the TypeScript client of the web API, from its OpenAPI description"

set -euo pipefail

bash tasks/_resources/apigen/webapi_client.sh gen/ts/webapi-client/gen
mise run prepare
