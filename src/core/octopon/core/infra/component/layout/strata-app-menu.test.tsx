import AppsIcon from "@mui/icons-material/AppsOutlined";
import PeopleIcon from "@mui/icons-material/PeopleOutlined";
import PersonIcon from "@mui/icons-material/PersonOutlined";
import { act, fireEvent, render, screen } from "@testing-library/react";
import { createMemoryRouter, RouterProvider, useLocation } from "react-router";
import { afterEach, describe, expect, it, vi } from "vitest";

import { StrataAppMenu } from "#/core/infra/component/layout/strata-app-menu";
import {
  type ShellMenu,
  ShellMenuContext,
} from "#/core/infra/component/shell/shell-menu-context";
import { DEFAULT_KEY_BINDINGS } from "#/core/infra/strata/strata-key-defaults";
import { Providers } from "#/core/testing/render";

vi.mock("#/core/infra/component/use-strata-key-bindings", () => ({
  useStrataKeyBindings: () => DEFAULT_KEY_BINDINGS,
}));

const MENU: ShellMenu = {
  entries: [
    { label: "Apps", to: "/app/organisations/12/apps", icon: AppsIcon },
    { label: "Members", to: "/app/organisations/12/members", icon: PeopleIcon },
  ],
  ownEntries: [{ label: "Account", to: "/app/account", icon: PersonIcon }],
  newEntries: [],
};

function Where() {
  return <p>at {useLocation().pathname}</p>;
}

function show(menu = MENU) {
  const router = createMemoryRouter(
    [
      {
        path: "*",
        Component: () => (
          <Providers>
            <ShellMenuContext.Provider value={menu}>
              <StrataAppMenu />
              <Where />
            </ShellMenuContext.Provider>
          </Providers>
        ),
      },
    ],
    { initialEntries: ["/app"] },
  );
  render(<RouterProvider router={router} />);
  return router;
}

function press(key: string, init: KeyboardEventInit = {}) {
  act(() => {
    fireEvent.keyDown(window, { key, ...init });
  });
}

function menu(): HTMLElement | null {
  return screen.queryByRole("dialog", { name: "Go to a place" });
}

function labelOf(name: string): string {
  return screen
    .getByRole("button", { name: `Go to ${name}` })
    .querySelector("[data-strata-app-menu-label]")!
    .getAttribute("data-strata-app-menu-label")!;
}

describe("StrataAppMenu", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("opens on q, and goes to the place a label is typed for", async () => {
    show();
    await screen.findByText("at /app");

    press("q");
    expect(menu()).not.toBeNull();
    for (const letter of labelOf("Members")) {
      press(letter);
    }

    expect(await screen.findByText(/^at .*members/u)).toBeTruthy();
    expect(menu()).toBeNull();
  });

  it("goes there on a click too", async () => {
    show();
    await screen.findByText("at /app");

    press("q");
    fireEvent.click(screen.getByRole("button", { name: "Go to Account" }));

    expect(await screen.findByText("at /app/account")).toBeInTheDocument();
  });

  it("dims what the letters typed rule out, and takes one back", async () => {
    const entries = Array.from({ length: 27 }, (_, at) => ({
      label: `App ${at}`,
      to: `/app/${at}`,
      icon: AppsIcon,
    }));
    show({ ...MENU, entries });
    await screen.findByText("at /app");

    press("q");
    const typed = () =>
      document.querySelector("[data-strata-app-menu-typed]")!.textContent;
    const long = Array.from(
      document.querySelectorAll("[data-strata-app-menu-label]"),
    )
      .map((it) => it.getAttribute("data-strata-app-menu-label")!)
      .find((it) => it.length > 1)!;
    press(long[0]);
    expect(typed()).toBe(long[0]);
    press("Backspace");
    expect(typed()).toBe("type a label, ⇧ for a new tab");
  });

  it("does not open when there is nowhere to go", async () => {
    show({ entries: [], ownEntries: [], newEntries: [] });
    await screen.findByText("at /app");

    press("q");
    expect(menu()).toBeNull();
  });

  it("opens a place in a new tab when a letter is typed with shift", async () => {
    const open = vi.spyOn(window, "open").mockReturnValue(null);
    show();
    await screen.findByText("at /app");

    press("q");
    const label = labelOf("Members");
    press(label[0].toUpperCase(), { shiftKey: true });
    for (const letter of label.slice(1)) {
      press(letter);
    }

    expect(open).toHaveBeenCalledWith(
      expect.stringContaining("members"),
      "_blank",
      "noopener,noreferrer",
    );
  });

  it("leaves on Escape, a click around it, or leaving the window", async () => {
    show();
    await screen.findByText("at /app");

    press("q");
    press("Escape");
    expect(menu()).toBeNull();

    press("q");
    fireEvent.click(menu()!);
    expect(menu()).toBeNull();

    press("q");
    act(() => {
      fireEvent.blur(window);
    });
    expect(menu()).toBeNull();
  });

  it("does not open over another menu", async () => {
    show();
    await screen.findByText("at /app");
    const other = document.createElement("div");
    other.setAttribute("data-strata-map", "true");
    document.body.appendChild(other);

    press("q");
    expect(menu()).toBeNull();
    other.remove();
  });
});
