import { useSyncExternalStore } from "react";

import type { StrataColorScheme } from "#/core/infra/component/strata-tokens";

const QUERY = "(prefers-color-scheme: dark)";

function subscribe(onChange: () => void) {
  const media = window.matchMedia(QUERY);
  media.addEventListener("change", onChange);
  return () => media.removeEventListener("change", onChange);
}

/**
 * The scheme a page is drawn in, which is the device's. The server hints at it,
 * from what it saw last, and a device that changes its mind takes effect at
 * once.
 */
export function useColorScheme(
  deviceHint: StrataColorScheme | null,
): StrataColorScheme {
  return useSyncExternalStore<StrataColorScheme>(
    subscribe,
    () => (window.matchMedia(QUERY).matches ? "dark" : "light"),
    () => deviceHint ?? "dark",
  );
}
