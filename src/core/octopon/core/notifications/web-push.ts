// What the browser does for a notification to reach it. Only for a page that runs in one.

import { AppShell } from "@octopon/webapi-client";

const SERVICE_WORKER_PATH = "/service-worker.js";

/** Whether a browser can get notifications from us, and if not, why. */
export enum PushSupport {
  READY = "ready",
  // The user said no, which only they can take back, in the browser.
  BLOCKED = "blocked",
  NONE = "none",
  // The desktop and mobile apps, which the push services of browsers don't reach.
  NOT_IN_APP = "not-in-app",
}

/** What came of asking to get them. */
export type PushSubscribed =
  // The address as the web API takes it: the channel, and how to reach the device.
  | { outcome: "subscribed"; pushAddress: string }
  // They closed the question with no answer, or answered no.
  | { outcome: "not-allowed" }
  | { outcome: "failed" };

export function pushSupport(appShell: AppShell): PushSupport {
  if (appShell !== AppShell.BROWSER) {
    return PushSupport.NOT_IN_APP;
  }
  if (
    !("serviceWorker" in navigator) ||
    !("PushManager" in window) ||
    !("Notification" in window)
  ) {
    return PushSupport.NONE;
  }
  return Notification.permission === "denied"
    ? PushSupport.BLOCKED
    : PushSupport.READY;
}

/**
 * Asks the user to allow notifications, if they have not yet, and has the browser
 * take ours. It has to come from a click, or browsers don't ask.
 */
export async function subscribeToPush(
  publicKey: string,
): Promise<PushSubscribed> {
  try {
    if ((await Notification.requestPermission()) !== "granted") {
      return { outcome: "not-allowed" };
    }
    await navigator.serviceWorker.register(SERVICE_WORKER_PATH);
    const { pushManager } = await navigator.serviceWorker.ready;
    // One from before may be dead at the push service, or for another key.
    await (await pushManager.getSubscription())?.unsubscribe();
    const subscription = await pushManager.subscribe({
      userVisibleOnly: true,
      applicationServerKey: fromBase64Url(publicKey),
    });
    return { outcome: "subscribed", pushAddress: pushAddressOf(subscription) };
  } catch (error) {
    console.error("Could not subscribe to web push", error);
    return { outcome: "failed" };
  }
}

/** Where this browser gets our notifications now, if it does. It asks nothing. */
export async function currentPushAddress(
  appShell: AppShell,
): Promise<string | undefined> {
  if (
    pushSupport(appShell) !== PushSupport.READY ||
    Notification.permission !== "granted"
  ) {
    return undefined;
  }
  const registration = await navigator.serviceWorker.getRegistration();
  const subscription = await registration?.pushManager.getSubscription();
  return subscription ? pushAddressOf(subscription) : undefined;
}

/**
 * What a browser keeps to tell whether the server knows its address, for the user
 * who is signed in now. The address is a secret, so this is only good for comparing.
 *
 * It is a 64 bit FNV-1a, far too short to get the long random address back from.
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

function pushAddressOf(subscription: PushSubscription): string {
  return `web-push ${JSON.stringify(subscription.toJSON())}`;
}

function fromBase64Url(text: string): Uint8Array<ArrayBuffer> {
  const binary = atob(text.replace(/-/g, "+").replace(/_/g, "/"));
  return Uint8Array.from(binary, (char) => char.charCodeAt(0));
}
