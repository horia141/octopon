import { ApiClient } from "@octopon/webapi-client";
import { redirect } from "react-router";

import { GLOBAL_PROPERTIES } from "#/core/config-server";
import { inferFrontDoorInfo } from "#/core/frontdoor.server";
import { FRONTDOOR_HEADER, TRACE_ID_HEADER } from "#/core/infra/names";

/** What a site has to tell core before its routes can ask for an API client. */
export interface ApiClientsAdapter {
  /** Where this site reaches the web API. */
  webApiServerUrl: string;
  /** The token of whoever is signed in, or undefined for a guest. */
  getAuthToken: (request: Request) => Promise<string | undefined>;
  /** Where to send a request that needs somebody signed in, and has nobody. */
  loginPath: string;
}

let registeredAdapter: ApiClientsAdapter | undefined = undefined;

/**
 * Called once, at module load, by each site. Requests are only served after every module has
 * loaded, so by the time a loader asks for a client this has run.
 */
export function registerApiClients(adapter: ApiClientsAdapter): void {
  registeredAdapter = adapter;
}

function getAdapter(): ApiClientsAdapter {
  if (registeredAdapter === undefined) {
    throw new Error(
      "No API clients adapter registered: the site should call registerApiClients when it starts",
    );
  }
  return registeredAdapter;
}

function apiClientFor(
  adapter: ApiClientsAdapter,
  request: Request,
  token: string | undefined,
): ApiClient {
  const frontDoor = inferFrontDoorInfo(
    GLOBAL_PROPERTIES.version,
    request.headers.get("User-Agent"),
  );

  return new ApiClient({
    BASE: adapter.webApiServerUrl,
    TOKEN: token,
    HEADERS: {
      [FRONTDOOR_HEADER]: `${frontDoor.clientVersion}:${frontDoor.appShell}:${frontDoor.appPlatform}:${frontDoor.appDistribution}`,
      [TRACE_ID_HEADER]: crypto.randomUUID(),
    },
  });
}

/** What calls the web API for one request, for somebody who may not be signed in. */
export async function getGuestApiClient(request: Request): Promise<ApiClient> {
  const adapter = getAdapter();
  return apiClientFor(adapter, request, await adapter.getAuthToken(request));
}

/** What calls it for somebody who got this token just now, and has no session yet. */
export function getApiClientWithToken(
  request: Request,
  token: string,
): ApiClient {
  return apiClientFor(getAdapter(), request, token);
}

/** What calls it for somebody who is. Anybody else is sent to sign in. */
export async function getLoggedInApiClient(
  request: Request,
): Promise<ApiClient> {
  const adapter = getAdapter();
  const token = await adapter.getAuthToken(request);
  if (token === undefined) {
    throw redirect(adapter.loginPath);
  }
  return apiClientFor(adapter, request, token);
}
