// How notifications reach the device that a page is open on. That is the push service of a browser,
// or the one of the phone or the Mac in our own apps. All of these ask the device, so they are only
// for once the page runs on one.

import { AppPlatform, AppShell, PushChannel } from "@octopon/webapi-client";

import type {} from "#/core/desktop-bridge";
import type { FrontDoorInfo } from "#/core/frontdoor.server";
import {
  currentPhonePushAddress,
  onPhonePushTap,
  phonePushSupport,
  subscribeToPhonePush,
} from "#/core/notifications/phone-push";
import type { PushOffering } from "#/core/notifications/push-offering";
import { PushSupport } from "#/core/notifications/push-support";
import {
  currentWebPushAddress,
  onWebPushClick,
  subscribeToWebPush,
  webPushSupport,
} from "#/core/notifications/web-push";
import { hasShellFeature, ShellFeature } from "#/core/shell-feature";

// That the user turned them on in this app. It can't tell otherwise: Android before 13 allows them to
// every app, and the Mac does not say.
const TURNED_ON_KEY = "notifications-turned-on";

/** What came of asking to get them. */
export type PushSubscribed =
  // The address as the web API takes it: the channel, and how to reach the device.
  | { outcome: "subscribed"; pushAddress: string }
  // They closed the question with no answer, or answered no.
  | { outcome: "not-allowed" }
  | { outcome: "failed" };

export async function pushSupport(
  frontDoor: FrontDoorInfo,
  offering: PushOffering,
): Promise<PushSupport> {
  if (!offering.channels.includes(pushChannel(frontDoor))) {
    return PushSupport.NOT_SET_UP;
  }
  if (frontDoor.appShell === AppShell.BROWSER) {
    return webPushSupport();
  }
  if (!hasShellFeature(frontDoor, ShellFeature.PUSH_NOTIFICATIONS)) {
    return PushSupport.OUTDATED_APP;
  }
  return frontDoor.appShell === AppShell.MOBILE_CAPACITOR
    ? await phonePushSupport()
    : PushSupport.READY;
}

/**
 * Asks the user to allow notifications, if they have not yet, and has the device take
 * ours. It has to come from a click, or browsers don't ask.
 */
export async function subscribeToPush(
  frontDoor: FrontDoorInfo,
  offering: PushOffering,
): Promise<PushSubscribed> {
  try {
    const pushAddress = await subscribe(frontDoor, offering);
    if (pushAddress === null) {
      return { outcome: "not-allowed" };
    }
    if (frontDoor.appShell !== AppShell.BROWSER) {
      window.localStorage.setItem(TURNED_ON_KEY, "yes");
    }
    return { outcome: "subscribed", pushAddress };
  } catch (error) {
    console.error("Could not subscribe to notifications", error);
    return { outcome: "failed" };
  }
}

/** Where the device gets our notifications now, if it does. It asks the user nothing. */
export async function currentPushAddress(
  frontDoor: FrontDoorInfo,
): Promise<string | undefined> {
  if (frontDoor.appShell === AppShell.BROWSER) {
    return await currentWebPushAddress();
  }
  if (
    !hasShellFeature(frontDoor, ShellFeature.PUSH_NOTIFICATIONS) ||
    window.localStorage.getItem(TURNED_ON_KEY) === null
  ) {
    return undefined;
  }
  return frontDoor.appShell === AppShell.MOBILE_CAPACITOR
    ? await currentPhonePushAddress(pushChannel(frontDoor))
    : await desktopPushAddress();
}

/**
 * Calls back with what a notification opens, when somebody clicks or taps one. Gives what
 * stops it.
 */
export function onNotificationOpened(
  frontDoor: FrontDoorInfo,
  onOpened: (path: unknown) => void,
): () => void {
  if (frontDoor.appShell === AppShell.BROWSER) {
    return onWebPushClick(onOpened);
  }
  if (!hasShellFeature(frontDoor, ShellFeature.PUSH_NOTIFICATIONS)) {
    return () => {};
  }
  return frontDoor.appShell === AppShell.MOBILE_CAPACITOR
    ? onPhonePushTap(onOpened)
    : (window.octoponDesktop?.onNotificationClick(onOpened) ?? (() => {}));
}

/**
 * What a device keeps to tell whether the server knows its address, for the user
 * who is signed in now. The address is a secret, so this is only good for comparing.
 *
 * It is a 64 bit FNV-1a, far too short to get the long random address back from.
 * `crypto.subtle` is not there on a page that is not over https, which is what an Android
 * emulator gets from a local instance.
 */
export function pushAddressMark(
  userRefId: string,
  pushAddress: string,
): string {
  let hash = 0xcbf29ce484222325n;
  for (const byte of new TextEncoder().encode(`${userRefId}:${pushAddress}`)) {
    hash = BigInt.asUintN(64, (hash ^ BigInt(byte)) * 0x100000001b3n);
  }
  return hash.toString(16).padStart(16, "0");
}

/** The way that a notification gets to where somebody is. */
function pushChannel({ appShell, appPlatform }: FrontDoorInfo): PushChannel {
  if (appShell === AppShell.BROWSER) {
    return PushChannel.WEB_PUSH;
  }
  return appPlatform === AppPlatform.MOBILE_ANDROID ||
    appPlatform === AppPlatform.TABLET_ANDROID
    ? PushChannel.FIREBASE
    : PushChannel.APPLE;
}

async function subscribe(
  frontDoor: FrontDoorInfo,
  offering: PushOffering,
): Promise<string | null> {
  switch (frontDoor.appShell) {
    case AppShell.BROWSER:
      return await subscribeToWebPush(offering.publicKey ?? "");
    case AppShell.MOBILE_CAPACITOR:
      return await subscribeToPhonePush(pushChannel(frontDoor));
    default:
      return await desktopPushAddress();
  }
}

async function desktopPushAddress(): Promise<string> {
  const token = await window.octoponDesktop?.pushToken();
  if (token === undefined) {
    throw new Error("The desktop app does not give what it said that it can");
  }
  return `${PushChannel.APPLE} ${token}`;
}
