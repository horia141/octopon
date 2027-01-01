import { AppDistribution, AppPlatform, AppShell } from "@octopon/webapi-client";
import { createCookie } from "react-router";
import { z } from "zod";

import { FRONTDOOR_COOKIE_NAME } from "#/core/infra/names";

/** How somebody came to a site: with which version of what, and on what. */
export interface FrontDoorInfo {
  clientVersion: string;
  appShell: AppShell;
  appPlatform: AppPlatform;
  appDistribution: AppDistribution;
  /** What the desktop or mobile app can do that a browser can't: see `ShellFeature`. */
  shellFeatures: string[];
}

// What the desktop and mobile apps say of themselves. Only those do: what the API
// takes for the shell of a program must not come from an address that anybody can open.
const FRONT_DOOR_INFO_SCHEMA = z.object({
  clientVersion: z.string().regex(/^\d+\.\d+\.\d+$/),
  appShell: z.enum([AppShell.DESKTOP_ELECTRON, AppShell.MOBILE_CAPACITOR]),
  appPlatform: z.nativeEnum(AppPlatform),
  appDistribution: z.nativeEnum(AppDistribution),
  // With commas between them in the address, and a list in our cookie. One that we don't
  // know is of a newer app, and one that says nothing is from before there were any.
  shellFeatures: z
    .union([z.string().transform((it) => it.split(",")), z.array(z.string())])
    .default([]),
});

// They open the front door each time they start, so it goes when they close.
function frontDoorCookie(secure: boolean) {
  return createCookie(FRONTDOOR_COOKIE_NAME, {
    httpOnly: true,
    path: "/",
    sameSite: "lax",
    secure: secure,
  });
}

/**
 * The `Set-Cookie` that remembers what an app says of itself in the address of the
 * front door, or null if we can't make sense of it. It is then taken for a browser.
 */
export async function saveFrontDoorInfo(
  said: URLSearchParams,
  secure: boolean,
): Promise<string | null> {
  const info = FRONT_DOOR_INFO_SCHEMA.safeParse(Object.fromEntries(said));
  return info.success
    ? await frontDoorCookie(secure).serialize(info.data)
    : null;
}

/**
 * How whoever makes this request came here: through the front door, as the desktop
 * and mobile apps do, or else in a browser, which is known by its user agent.
 */
export async function loadFrontDoorInfo(
  serverVersion: string,
  request: Request,
): Promise<FrontDoorInfo> {
  const info = FRONT_DOOR_INFO_SCHEMA.safeParse(
    await frontDoorCookie(false).parse(request.headers.get("Cookie")),
  );
  if (info.success) {
    return info.data;
  }
  return {
    clientVersion: serverVersion,
    appShell: AppShell.BROWSER,
    appPlatform: inferPlatform(request.headers.get("User-Agent") ?? ""),
    appDistribution: AppDistribution.WEB,
    shellFeatures: [],
  };
}

// All that is asked of a user agent is whether it is a phone, a tablet or a
// computer, and of which make. An Android tablet is the Android that does not say
// "Mobile". An iPad says it is a Mac, unless the person asks for mobile sites, and
// we can't tell the two apart.
function inferPlatform(userAgent: string): AppPlatform {
  if (/iPhone|iPod/.test(userAgent)) {
    return AppPlatform.MOBILE_IOS;
  }
  if (/iPad/.test(userAgent)) {
    return AppPlatform.TABLET_IOS;
  }
  if (/Android/.test(userAgent)) {
    return /Mobile/.test(userAgent)
      ? AppPlatform.MOBILE_ANDROID
      : AppPlatform.TABLET_ANDROID;
  }
  if (/Windows/.test(userAgent)) {
    return AppPlatform.DESKTOP_WINDOWS;
  }
  if (/Linux|CrOS|X11/.test(userAgent)) {
    return AppPlatform.DESKTOP_LINUX;
  }
  return AppPlatform.DESKTOP_MACOS;
}
