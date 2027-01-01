import { randomUUID } from "node:crypto";

import { createCookie } from "react-router";
import { z } from "zod";

import { DEVICE_COOKIE_NAME } from "#/core/infra/names";

const DEVICE_COOKIE_SCHEMA = z.object({
  // The random id of the browser, which has none of its own.
  id: z.string().optional(),
  // What was last registered, to tell when there is something new to say.
  registered: z.string().optional(),
  // A mark of where the server was last told to push to (`pushAddressMark`), for a
  // device that gets notifications.
  pushed: z.string().optional(),
});

/** What we remember about a device, on the device. */
export type DeviceCookie = z.infer<typeof DEVICE_COOKIE_SCHEMA>;

// Host-only, with no Domain attribute, like the rest of our cookies.
function deviceCookie(secure: boolean) {
  return createCookie(DEVICE_COOKIE_NAME, {
    httpOnly: true,
    // A year from the last visit, as it is saved again at least once a day.
    maxAge: 60 * 60 * 24 * 365,
    path: "/",
    sameSite: "lax",
    secure: secure,
  });
}

/** The `Set-Cookie` that remembers this. */
export async function saveDeviceCookie(
  device: DeviceCookie,
  secure: boolean,
): Promise<string> {
  return await deviceCookie(secure).serialize(device);
}

/** What is remembered on the device that a request comes from. */
export async function loadDeviceCookie(
  request: Request,
): Promise<DeviceCookie> {
  const raw = await deviceCookie(false).parse(request.headers.get("Cookie"));
  const parsed = DEVICE_COOKIE_SCHEMA.safeParse(raw);
  return parsed.success ? parsed.data : {};
}

/**
 * Gives an id to a browser that has none, as a cookie to set, or null when it
 * has one.
 *
 * This and registering are apart on purpose: the id counts only once the browser
 * sends it back. Several tabs opened together, in a browser we don't know, get an
 * id each and keep only the last one, so they end up as one device and not many.
 */
export async function ensureDeviceCookie(
  request: Request,
  secure: boolean,
): Promise<string | null> {
  const cookie = await loadDeviceCookie(request);
  if (cookie.id !== undefined) {
    return null;
  }
  return await saveDeviceCookie({ ...cookie, id: randomUUID() }, secure);
}
