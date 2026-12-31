import { ColorScheme } from "@octopon/webapi-client";
import { useSyncExternalStore } from "react";

import type { StrataColorScheme } from "#/core/infra/component/strata-tokens";

const QUERY = "(prefers-color-scheme: dark)";

function subscribe(onChange: () => void) {
  const media = window.matchMedia(QUERY);
  media.addEventListener("change", onChange);
  return () => media.removeEventListener("change", onChange);
}

/**
 * The scheme a page is drawn in: the one that the user picked, or the device's.
 * The server hints at the device's, from what it saw last, and a device that
 * changes its mind takes effect at once.
 */
export function useColorScheme(
  preference: ColorScheme,
  deviceHint: StrataColorScheme | null,
): StrataColorScheme {
  const device = useSyncExternalStore<StrataColorScheme>(
    subscribe,
    () => (window.matchMedia(QUERY).matches ? "dark" : "light"),
    () => deviceHint ?? "dark",
  );
  switch (preference) {
    case ColorScheme.LIGHT:
      return "light";
    case ColorScheme.DARK:
      return "dark";
    case ColorScheme.SYSTEM:
      return device;
  }
}
