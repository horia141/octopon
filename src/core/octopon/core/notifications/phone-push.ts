// The notifications of the mobile app, through the plugin that it has for them. That is loaded only
// once it is needed, as browsers have no use for it.

import { PushChannel } from "@octopon/webapi-client";

import { PushSupport } from "#/core/notifications/push-support";

// What people see in the settings of an Android phone, and can turn off there. The server sends
// with this id (`firebase_push.py`).
const ANDROID_CHANNEL = {
  id: "notifications",
  name: "Notifications",
  importance: 4,
} as const;

// A phone with no network may never answer.
const TOKEN_TIMEOUT_MS = 20_000;

// It is the module that is given and never the plugin in it, as that takes `then` for one more thing
// to ask the phone.
const load = () => import("@capacitor/push-notifications");

/** Whether the phone lets the app have notifications, as far as it says. */
export async function phonePushSupport(): Promise<PushSupport> {
  const { PushNotifications } = await load();
  const { receive } = await PushNotifications.checkPermissions();
  return receive === "denied" ? PushSupport.BLOCKED_IN_APP : PushSupport.READY;
}

/**
 * Asks the user to allow notifications, if they have not yet, and the phone where to send
 * them. Gives null if they did not allow it.
 */
export async function subscribeToPhonePush(
  channel: PushChannel,
): Promise<string | null> {
  const { PushNotifications } = await load();
  const { receive } = await PushNotifications.requestPermissions();
  return receive === "granted" ? await register(channel) : null;
}

/** Where the app gets our notifications now, if the phone lets it. It asks nothing. */
export async function currentPhonePushAddress(
  channel: PushChannel,
): Promise<string | undefined> {
  const { PushNotifications } = await load();
  const { receive } = await PushNotifications.checkPermissions();
  return receive === "granted" ? await register(channel) : undefined;
}

/**
 * Calls back with what a notification opens, when one is tapped. A tap that opened the
 * app waits in it for this, however long the page takes to be there. Gives what stops it.
 */
export function onPhonePushTap(onTap: (path: unknown) => void): () => void {
  const listening = load().then(({ PushNotifications }) =>
    PushNotifications.addListener(
      "pushNotificationActionPerformed",
      ({ actionId, notification }) => {
        if (actionId === "tap") {
          onTap(notification.data?.path);
        }
      },
    ),
  );
  listening.catch((error: unknown) =>
    console.error("Could not listen for taps on notifications", error),
  );
  return () => {
    listening.then((handle) => handle.remove()).catch(() => {});
  };
}

/** Asks the phone where the app gets its notifications. */
async function register(channel: PushChannel): Promise<string> {
  const { PushNotifications } = await load();
  if (channel === PushChannel.FIREBASE) {
    await PushNotifications.createChannel(ANDROID_CHANNEL);
  }

  // The answer is an event, and on an iPhone one that nobody listens to is lost.
  let resolve: (token: string) => void = () => {};
  let reject: (error: Error) => void = () => {};
  const token = new Promise<string>((...both) => ([resolve, reject] = both));
  const listening = await Promise.all([
    PushNotifications.addListener("registration", ({ value }) =>
      resolve(value),
    ),
    PushNotifications.addListener("registrationError", ({ error }) =>
      reject(new Error(error)),
    ),
  ]);
  const timer = setTimeout(
    () => reject(new Error("The phone did not answer")),
    TOKEN_TIMEOUT_MS,
  );
  try {
    const [, value] = await Promise.all([PushNotifications.register(), token]);
    return `${channel} ${value}`;
  } finally {
    clearTimeout(timer);
    await Promise.all(listening.map((handle) => handle.remove()));
  }
}
