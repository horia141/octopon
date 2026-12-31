import AppsIcon from "@mui/icons-material/AppsOutlined";
import { renderHook } from "@testing-library/react";
import type { ReactNode } from "react";
import { expect, it } from "vitest";

import { useStrataFooterKeysOptions } from "#/core/infra/component/layout/use-strata-footer-keys-options";
import {
  type ShellMenu,
  ShellMenuContext,
} from "#/core/infra/component/shell/shell-menu-context";

const NOTHING: ShellMenu = { entries: [], ownEntries: [], newEntries: [] };
const APPS = { label: "Apps", to: "/apps", icon: AppsIcon };

it.each([
  [NOTHING, { places: false, kinds: false }],
  [
    { ...NOTHING, entries: [APPS] },
    { places: true, kinds: false },
  ],
  [
    { ...NOTHING, ownEntries: [APPS] },
    { places: true, kinds: false },
  ],
  [
    { ...NOTHING, newEntries: [{ label: "App", to: "/apps/new" }] },
    { places: false, kinds: true },
  ],
])("follows what the menu has", (menu, expected) => {
  const { result } = renderHook(() => useStrataFooterKeysOptions(), {
    wrapper: (props: { children: ReactNode }) => (
      <ShellMenuContext.Provider value={menu}>
        {props.children}
      </ShellMenuContext.Provider>
    ),
  });

  expect(result.current).toEqual({ newTab: true, ...expected });
});
