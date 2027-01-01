/** Whether the device that a page is open on can get our notifications, and if not, why. */
export enum PushSupport {
  READY = "ready",
  // The user said no, which only they can take back, in the browser.
  BLOCKED = "blocked",
  // The same in the mobile app, where it is in the settings of the phone.
  BLOCKED_IN_APP = "blocked-in-app",
  // A browser that has no such thing.
  NONE = "none",
  // A desktop or mobile app that can't ask for them: from before it could, or not signed for it.
  OUTDATED_APP = "outdated-app",
  // This instance has no keys for what would bring them here.
  NOT_SET_UP = "not-set-up",
}

/** What to tell somebody who can't turn them on here. */
export function whyNotOf(
  support: PushSupport,
  publicName: string,
): string | undefined {
  switch (support) {
    case PushSupport.READY:
      return undefined;
    case PushSupport.BLOCKED:
      return `Notifications from ${publicName} are blocked in this browser. Allow them for this site in the browser's settings, then come back here.`;
    case PushSupport.NONE:
      return `${publicName} can't show notifications in this browser. It can in most of those on computers and on Android.`;
    case PushSupport.BLOCKED_IN_APP:
      return `Notifications from ${publicName} are turned off on this device. Allow them for ${publicName} in the device's settings, then come back here.`;
    case PushSupport.OUTDATED_APP:
      return `This version of ${publicName} can't show notifications. If there is a newer one, update it, and then come back here.`;
    case PushSupport.NOT_SET_UP:
      return `${publicName} is not set up to send notifications here. Other devices or browsers may get them.`;
  }
}
