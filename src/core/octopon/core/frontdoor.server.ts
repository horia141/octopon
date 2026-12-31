import { AppDistribution, AppPlatform, AppShell } from "@octopon/webapi-client";

/** How somebody came to a site: with which version of what, and on what. */
export interface FrontDoorInfo {
  clientVersion: string;
  appShell: AppShell;
  appPlatform: AppPlatform;
  appDistribution: AppDistribution;
}

/** What is known of somebody by their browser. That is all there is so far. */
export function inferFrontDoorInfo(
  serverVersion: string,
  userAgent: string | null,
): FrontDoorInfo {
  return {
    clientVersion: serverVersion,
    appShell: AppShell.BROWSER,
    appPlatform: inferPlatform(userAgent ?? ""),
    appDistribution: AppDistribution.WEB,
  };
}

// All that is asked of a user agent is whether it is a phone or a tablet, and
// of which make. An Android tablet is the Android that does not say "Mobile".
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
  return AppPlatform.DESKTOP_MACOS;
}
