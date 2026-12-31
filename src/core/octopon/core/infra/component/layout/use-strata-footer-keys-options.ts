import { useContext } from "react";

import { useStrataNewTab } from "#/core/infra/component/layout/use-strata-new-tab";
import { ShellMenuContext } from "#/core/infra/component/shell/shell-menu-context";
import type { StrataFooterKeysOptions } from "#/core/infra/strata/strata-footer-keys";

/** What the keys that work anywhere have to work with, for who is looking. */
export function useStrataFooterKeysOptions(): StrataFooterKeysOptions {
  const menu = useContext(ShellMenuContext);
  const newTab = useStrataNewTab();
  return {
    newTab,
    places: menu.entries.length + menu.ownEntries.length > 0,
    kinds: menu.newEntries.length > 0,
  };
}
