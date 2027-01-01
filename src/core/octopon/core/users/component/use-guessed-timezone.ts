import { useSyncExternalStore } from "react";

import { guessTimezone } from "#/core/common/timezone";

/**
 * The timezone of the browser. Only that knows, so it is UTC until the page is
 * alive in it. It does not change while somebody signs up, so there is nothing
 * to subscribe to.
 */
export function useGuessedTimezone(): string {
  return useSyncExternalStore(
    () => () => undefined,
    guessTimezone,
    () => "UTC",
  );
}
