// What the shared pages need of the desktop app: see `#adapter` in `src/shell/env.d.ts`.
import type {} from "@octopon/core/desktop-bridge";
import { ShellFeature } from "@octopon/core/shell-feature";

export async function init(): Promise<void> {}

export async function frontDoorUrl(): Promise<string> {
  const url = new URL(__DESKTOP__.frontDoorUrl);
  // It is only there in a signed app.
  if (window.octoponDesktop) {
    url.searchParams.set("shellFeatures", ShellFeature.PUSH_NOTIFICATIONS);
  }
  return url.toString();
}

/** Without a window, the app quits. */
export function quit(): void {
  window.close();
}
