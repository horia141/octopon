import { ApiClient } from "@octopon/webapi-client";

import { GLOBAL_PROPERTIES } from "#/core/config-server";
import { inferFrontDoorInfo } from "#/core/frontdoor.server";
import { FRONTDOOR_HEADER, TRACE_ID_HEADER } from "#/core/infra/names";

/** What a site has to tell core before its routes can ask for an API client. */
export interface ApiClientsAdapter {
  /** Where this site reaches the web API. */
  webApiServerUrl: string;
}

let registeredAdapter: ApiClientsAdapter | undefined = undefined;

/**
 * Called once, at module load, by each site. Requests are only served after every module has
 * loaded, so by the time a loader asks for a client this has run.
 */
export function registerApiClients(adapter: ApiClientsAdapter): void {
  registeredAdapter = adapter;
}

/** What calls the web API for one request, for somebody who may not be signed in. */
export function getGuestApiClient(request: Request): ApiClient {
  if (registeredAdapter === undefined) {
    throw new Error(
      "No API clients adapter registered: the site should call registerApiClients when it starts",
    );
  }

  const frontDoor = inferFrontDoorInfo(
    GLOBAL_PROPERTIES.version,
    request.headers.get("User-Agent"),
  );

  return new ApiClient({
    BASE: registeredAdapter.webApiServerUrl,
    HEADERS: {
      [FRONTDOOR_HEADER]: `${frontDoor.clientVersion}:${frontDoor.appShell}:${frontDoor.appPlatform}:${frontDoor.appDistribution}`,
      [TRACE_ID_HEADER]: crypto.randomUUID(),
    },
  });
}
