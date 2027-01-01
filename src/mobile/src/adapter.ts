// What the shared pages need of the mobile app: see `#adapter` in `src/shell/env.d.ts`.
import { Capacitor } from "@capacitor/core";
import { Device } from "@capacitor/device";
import { SplashScreen } from "@capacitor/splash-screen";
import { ShellFeature } from "@octopon/core/shell-feature";
import { AppDistribution, AppPlatform, AppShell } from "@octopon/webapi-client";

/** The first page is there, so what the phone shows until then can go. */
export async function init(): Promise<void> {
  await SplashScreen.hide();
}

export async function frontDoorUrl(): Promise<string> {
  const url = new URL("/frontdoor", __MOBILE__.webUiUrl);
  const isIos = Capacitor.getPlatform() === "ios";
  url.search = new URLSearchParams({
    clientVersion: __MOBILE__.clientVersion,
    appShell: AppShell.MOBILE_CAPACITOR,
    shellFeatures: shellFeatures(isIos, url).join(","),
    ...(isIos
      ? {
          appPlatform: (await isIPad())
            ? AppPlatform.TABLET_IOS
            : AppPlatform.MOBILE_IOS,
          appDistribution: AppDistribution.APP_STORE,
        }
      : {
          appPlatform: isAndroidTablet()
            ? AppPlatform.TABLET_ANDROID
            : AppPlatform.MOBILE_ANDROID,
          appDistribution: AppDistribution.GOOGLE_PLAY_STORE,
        }),
  }).toString();
  return url.toString();
}

/** A phone does that itself. */
export const quit = null;

/** What the phone can do for the web UI. */
function shellFeatures(isIos: boolean, webUi: URL): ShellFeature[] {
  // Capacitor lets a page on an iPhone ask the phone for something only over https.
  if (isIos && webUi.protocol !== "https:") {
    return [];
  }
  return [
    ShellFeature.NATIVE_SIGN_IN,
    // Without Firebase, the app on Android would crash when it asks for them.
    ...(isIos || __MOBILE__.hasFirebase
      ? [ShellFeature.PUSH_NOTIFICATIONS]
      : []),
  ];
}

async function isIPad(): Promise<boolean> {
  return (await Device.getInfo()).model.includes("iPad");
}

// Android's own rule: a screen at least 600dp wide on its short side is a tablet's
// (`sw600dp`). In the WebView a CSS pixel is a dp already, so the screen's size is not
// divided by the pixel ratio.
const ANDROID_TABLET_MIN_WIDTH_DP = 600;

function isAndroidTablet(): boolean {
  return (
    Math.min(window.screen.width, window.screen.height) >=
    ANDROID_TABLET_MIN_WIDTH_DP
  );
}
