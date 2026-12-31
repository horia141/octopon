import { redirectDocument } from "react-router";

import { destroySession, getSession } from "~/sessions";

/** Ends the session of whoever is signed in, and sends them to sign in. */
export async function logoutAndRedirectToLogin(request: Request) {
  const session = await getSession(request.headers.get("Cookie"));

  return redirectDocument("/app/lifecycle/login/local/login", {
    headers: { "Set-Cookie": await destroySession(session) },
  });
}
