import { useContext, useMemo } from "react";
import type { UIMatch } from "react-router";
import {
  UNSAFE_DataRouterDataContext as DataRouterDataContext,
  useMatches,
} from "react-router";

import { strataLevelOf } from "#/core/infra/strata/strata-level-of";

/**
 * The routes of the address that are on screen. If one of them did not load,
 * what is there says so, and nothing that is inside of it shows. So no column
 * is kept for those: the message would be out of view behind them.
 */
export function useOpenMatches(): UIMatch[] {
  const matches = useMatches();
  const errors = useContext(DataRouterDataContext)?.errors;
  return useMemo(() => {
    const failed = matches.findIndex((match) => match.id in (errors ?? {}));
    if (failed < 0) {
      return matches;
    }
    // A route that has no column of its own says it in the next one that has.
    const last = matches.findIndex(
      (match, at) => at >= failed && strataLevelOf(match.handle) !== null,
    );
    return last < 0 ? matches : matches.slice(0, last + 1);
  }, [matches, errors]);
}
