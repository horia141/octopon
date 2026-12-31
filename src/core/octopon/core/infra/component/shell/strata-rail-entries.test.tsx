import AppsIcon from "@mui/icons-material/AppsOutlined";
import PeopleIcon from "@mui/icons-material/PeopleOutlined";
import PersonIcon from "@mui/icons-material/PersonOutlined";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import {
  type ShellMenu,
  ShellMenuContext,
} from "#/core/infra/component/shell/shell-menu-context";
import { StrataRailEntries } from "#/core/infra/component/shell/strata-rail-entries";
import { renderWithProviders } from "#/core/testing/render";

const MENU: ShellMenu = {
  entries: [
    { label: "Apps", to: "/app/organisations/12/apps", icon: AppsIcon },
    { label: "Members", to: "/app/organisations/12/members", icon: PeopleIcon },
  ],
  ownEntries: [{ label: "Admin", to: "/app/admin", icon: PersonIcon }],
  newEntries: [],
};

function show(options: {
  path?: string;
  expanded?: boolean;
  canExpand?: boolean;
  onToggleExpanded?: () => void;
  onNavigate?: () => void;
}) {
  return renderWithProviders(
    <ShellMenuContext.Provider value={MENU}>
      <StrataRailEntries
        expanded={options.expanded ?? false}
        canExpand={options.canExpand ?? false}
        onToggleExpanded={options.onToggleExpanded ?? (() => {})}
        onNavigate={options.onNavigate}
      />
    </ShellMenuContext.Provider>,
    {
      path: options.path,
      routes: [
        { path: "/app/organisations/12/members", Component: () => null },
      ],
    },
  );
}

describe("StrataRailEntries", () => {
  it("lists the places, the one here marked, and the account last", async () => {
    show({ path: "/app/organisations/12/apps/3" });

    const apps = await screen.findByRole("link", { name: "Apps" });
    expect(apps).toHaveAttribute("aria-current", "page");
    expect(screen.getByRole("link", { name: "Members" })).not.toHaveAttribute(
      "aria-current",
    );
    expect(
      [...document.querySelectorAll("a, button")].map((it) =>
        it.getAttribute("aria-label"),
      ),
    ).toEqual(["Apps", "Members", "Admin", "Account"]);
  });

  it("says when somebody goes somewhere", async () => {
    const onNavigate = vi.fn();
    const { user } = show({ onNavigate });

    await user.click(await screen.findByRole("link", { name: "Members" }));

    expect(onNavigate).toHaveBeenCalledOnce();
  });

  it("offers to widen the rail where there is room", async () => {
    const onToggleExpanded = vi.fn();
    const { user } = show({ canExpand: true, onToggleExpanded });

    await user.click(
      await screen.findByRole("button", { name: "Expand menu" }),
    );

    expect(onToggleExpanded).toHaveBeenCalledOnce();
  });
});
