import { ApiClient } from "@octopon/webapi-client";
import { redirect } from "react-router";

import { GLOBAL_PROPERTIES } from "#/core/config-server";
import { loadFrontDoorInfo } from "#/core/frontdoor.server";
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

async function apiClientFor(
  adapter: ApiClientsAdapter,
  request: Request,
  token: string | undefined,
): Promise<ApiClient> {
  const frontDoor = await loadFrontDoorInfo(GLOBAL_PROPERTIES.version, request);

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
  const token = await adapter.getAuthToken(request);
  return await apiClientFor(adapter, request, token);
}

/** What calls it for somebody who got this token just now, and has no session yet. */
export async function getApiClientWithToken(
  request: Request,
  token: string,
): Promise<ApiClient> {
  return await apiClientFor(getAdapter(), request, token);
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
  return await apiClientFor(adapter, request, token);
}
