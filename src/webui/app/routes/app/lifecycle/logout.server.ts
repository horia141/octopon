import { redirectDocument } from "react-router";

import { destroySession, getSession } from "~/sessions";

const LOGIN_PATH = "/app/lifecycle/login/local/login";

/** Ends the session of whoever is signed in, and sends them to sign in, unless told otherwise. */
export async function logoutAndRedirect(request: Request, to = LOGIN_PATH) {
  const session = await getSession(request.headers.get("Cookie"));

  return redirectDocument(to, {
    headers: { "Set-Cookie": await destroySession(session) },
  });
}
