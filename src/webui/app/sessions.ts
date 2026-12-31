import { SESSION_COOKIE_NAME } from "@octopon/core/infra/names";
import { createCookieSessionStorage } from "react-router";

import { SERVICE_PROPERTIES } from "~/logic/config.server";

const { getSession, commitSession, destroySession } =
  createCookieSessionStorage({
    cookie: {
      name: SESSION_COOKIE_NAME,
      httpOnly: true,
      maxAge: 60 * 60 * 24 * 30, // 30 days
      path: "/",
      // Not strict, or whoever follows a link to here is not signed in.
      sameSite: "lax",
      secure: SERVICE_PROPERTIES.sessionCookieSecure,
      // No Domain attribute, so the cookie is host-only: the browser sends it
      // back to exactly the host that served the app and to nothing else.
      secrets: [SERVICE_PROPERTIES.sessionCookieSecret],
    },
  });

export { getSession, commitSession, destroySession };
