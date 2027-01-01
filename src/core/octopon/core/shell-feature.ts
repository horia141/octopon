import type { FrontDoorInfo } from "#/core/frontdoor.server";

/**
 * What the desktop or mobile app can do for the web UI. Somebody can have an older one, so each
 * says which of these it has, and the web UI asks it only for those.
 */
export enum ShellFeature {
  /** Signing in with Google and Apple through the phone. */
  NATIVE_SIGN_IN = "native-sign-in",
  /** Getting notifications from Apple or Google, and saying which one was opened. */
  PUSH_NOTIFICATIONS = "push-notifications",
}

export function hasShellFeature(
  frontDoor: FrontDoorInfo,
  feature: ShellFeature,
): boolean {
  return frontDoor.shellFeatures.includes(feature);
}
