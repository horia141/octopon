import { Outlet } from "react-router";

import { StrataSectionsContext } from "#/core/infra/component/strata-sections-context";

/**
 * The branch or leaf panel nested under this one. It is not in the stack of
 * sections of the panel it is drawn from, even where that stack wraps it: its
 * own sections are not that panel's.
 */
export function NestedOutlet() {
  return (
    <StrataSectionsContext.Provider value={null}>
      <Outlet />
    </StrataSectionsContext.Provider>
  );
}
