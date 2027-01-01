import type { ColumnSpec } from "#/core/infra/strata/layout";
import { strataPathFrom } from "#/core/infra/strata/strata-path-from";
import { useOpenMatches } from "#/core/infra/strata/use-open-matches";

/** The panels the current URL opens, for the Strata unit layout. */
export function useStrataPath(): ColumnSpec[] {
  return strataPathFrom(useOpenMatches());
}
