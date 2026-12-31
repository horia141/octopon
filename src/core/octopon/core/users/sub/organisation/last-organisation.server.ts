import { createCookie } from "react-router";

import { LAST_ORGANISATION_COOKIE_NAME } from "#/core/infra/names";

// It only decides where `/app` goes. What a page is about is in its address, so
// two tabs can be in two organisations.
function lastOrganisationCookie(secure: boolean) {
  return createCookie(LAST_ORGANISATION_COOKIE_NAME, {
    httpOnly: true,
    maxAge: 60 * 60 * 24 * 365,
    // Not `/app`: the data of that page comes from `/app.data`, which is not in it.
    path: "/",
    sameSite: "lax",
    secure: secure,
  });
}

/** The `Set-Cookie` that makes this the organisation that was used last. */
export async function saveLastOrganisation(refId: string, secure: boolean) {
  return await lastOrganisationCookie(secure).serialize(refId);
}

/** The id of the organisation used last in this browser, or `null`. */
export async function loadLastOrganisation(
  cookieHeader: string | null,
): Promise<string | null> {
  const refId = await lastOrganisationCookie(false).parse(cookieHeader);
  return typeof refId === "string" && refId !== "" ? refId : null;
}
