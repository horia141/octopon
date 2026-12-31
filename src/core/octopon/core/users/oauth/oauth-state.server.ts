import { createCookie } from "react-router";

import {
  APPLE_OAUTH_STATE_COOKIE_NAME,
  GOOGLE_OAUTH_STATE_COOKIE_NAME,
} from "#/core/infra/names";

/** Who says who somebody is. */
export type OauthProvider = "google" | "apple";

const COOKIE_NAMES: Record<OauthProvider, string> = {
  google: GOOGLE_OAUTH_STATE_COOKIE_NAME,
  apple: APPLE_OAUTH_STATE_COOKIE_NAME,
};

// The state goes along to Google or Apple and comes back from it. It is in this cookie
// too, so that only the browser that left can go on: otherwise somebody could have
// another person open a link that signs them in as them, or that connects their
// account there to the one that the other person has here.
function oauthStateCookie(provider: OauthProvider, secure: boolean) {
  return createCookie(COOKIE_NAMES[provider], {
    httpOnly: true,
    maxAge: 60 * 10,
    // Where the pages for signing in are, and those for connecting.
    path: "/app/lifecycle",
    // Not strict, or it would not come along when they are sent back.
    sameSite: "lax",
    secure,
  });
}

/** The `Set-Cookie` that keeps the state of somebody who leaves. */
export async function saveOauthState(
  provider: OauthProvider,
  state: string,
  secure: boolean,
): Promise<string> {
  return await oauthStateCookie(provider, secure).serialize(state);
}

/** The one that forgets it, once they are back. */
export async function clearOauthState(
  provider: OauthProvider,
  secure: boolean,
): Promise<string> {
  return await oauthStateCookie(provider, secure).serialize("", { maxAge: 0 });
}

/** The state that this browser left with, or `null` if it did not. */
export async function loadOauthState(
  provider: OauthProvider,
  cookieHeader: string | null,
): Promise<string | null> {
  const state = await oauthStateCookie(provider, false).parse(cookieHeader);
  return typeof state === "string" && state !== "" ? state : null;
}
