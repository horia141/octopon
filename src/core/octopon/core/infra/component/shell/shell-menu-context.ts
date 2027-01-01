import { createContext } from "react";

import type { NewEntityEntry } from "#/core/infra/component/shell/new-entity-entry";
import type { RailEntry } from "#/core/infra/component/shell/rail-entry";

/**
 * Where somebody can go, and what they can make. The menu on the left, the menu
 * of places and that of new things all follow it, so what is not in it is not
 * offered anywhere.
 */
export interface ShellMenu {
  /** The places of the organisation, at the top. */
  entries: readonly RailEntry[];
  /** The places that are not of an organisation, in the menu of the account. */
  ownEntries: readonly RailEntry[];
  /** The kinds of things they can make. */
  newEntries: readonly NewEntityEntry[];
}

export const ShellMenuContext = createContext<ShellMenu>({
  entries: [],
  ownEntries: [],
  newEntries: [],
});
