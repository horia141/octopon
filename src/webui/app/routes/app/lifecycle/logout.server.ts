import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { disconnectDevice } from "@octopon/core/notifications/notifications.server";
import { redirectDocument } from "react-router";

import { SERVICE_PROPERTIES } from "~/logic/config.server";
import { destroySession, getSession } from "~/sessions";

const LOGIN_PATH = "/app/lifecycle/login/local/login";

/** Ends the session of whoever is signed in, and sends them to sign in, unless told otherwise. */
export async function logoutAndRedirect(request: Request, to = LOGIN_PATH) {
  // While they are still signed in, as it is them whose notifications stop here.
  const deviceCookie = await disconnectDevice(
    request,
    () => getLoggedInApiClient(request),
    SERVICE_PROPERTIES.sessionCookieSecure,
  );
  const session = await getSession(request.headers.get("Cookie"));

  const headers = new Headers({ "Set-Cookie": await destroySession(session) });
  if (deviceCookie !== null) {
    headers.append("Set-Cookie", deviceCookie);
  }
  return redirectDocument(to, { headers });
}
