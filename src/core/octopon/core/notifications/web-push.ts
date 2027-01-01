// What the browser does for a notification to reach it. Only for a page that runs in one.

import { PushSupport } from "#/core/notifications/push-support";

const SERVICE_WORKER_PATH = "/service-worker.js";

export function webPushSupport(): PushSupport {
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
 * Asks the user to allow notifications, if they have not yet, and has the browser take
 * ours. Gives where to push to, or null if they did not allow it.
 */
export async function subscribeToWebPush(
  publicKey: string,
): Promise<string | null> {
  if ((await Notification.requestPermission()) !== "granted") {
    return null;
  }
  await navigator.serviceWorker.register(SERVICE_WORKER_PATH);
  const { pushManager } = await navigator.serviceWorker.ready;
  // One from before may be dead at the push service, or for another key.
  await (await pushManager.getSubscription())?.unsubscribe();
  const subscription = await pushManager.subscribe({
    userVisibleOnly: true,
    applicationServerKey: fromBase64Url(publicKey),
  });
  return pushAddressOf(subscription);
}

/** Where this browser gets our notifications now, if it does. It asks nothing. */
export async function currentWebPushAddress(): Promise<string | undefined> {
  if (
    webPushSupport() !== PushSupport.READY ||
    Notification.permission !== "granted"
  ) {
    return undefined;
  }
  const registration = await navigator.serviceWorker.getRegistration();
  const subscription = await registration?.pushManager.getSubscription();
  return subscription ? pushAddressOf(subscription) : undefined;
}

/**
 * Calls back with what a notification opens, when one is clicked and the service worker
 * picks this tab for it. Gives what stops it.
 */
export function onWebPushClick(onClick: (path: unknown) => void): () => void {
  // A browser has none on a page that is not over https.
  if (!("serviceWorker" in navigator)) {
    return () => {};
  }
  const { serviceWorker } = navigator;

  function listener({ data }: MessageEvent) {
    if (data?.type === "open-page") {
      onClick(data.path);
    }
  }

  serviceWorker.addEventListener("message", listener);
  return () => serviceWorker.removeEventListener("message", listener);
}

function pushAddressOf(subscription: PushSubscription): string {
  return `web-push ${JSON.stringify(subscription.toJSON())}`;
}

function fromBase64Url(text: string): Uint8Array<ArrayBuffer> {
  const binary = atob(text.replace(/-/g, "+").replace(/_/g, "/"));
  return Uint8Array.from(binary, (char) => char.charCodeAt(0));
}
