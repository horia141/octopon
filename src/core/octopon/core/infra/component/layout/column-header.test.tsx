import { fireEvent, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { ColumnHeader } from "#/core/infra/component/layout/column-header";
import { StrataCommandsContext } from "#/core/infra/component/layout/strata-commands-context";
import { StrataCommandsRegistry } from "#/core/infra/component/layout/strata-commands-registry";
import { strataScrollColumn } from "#/core/infra/component/layout/strata-scroll-column";
import type { StrataColumnPosition } from "#/core/infra/component/layout/use-strata-position";
import { DEFAULT_KEY_BINDINGS } from "#/core/infra/strata/strata-key-defaults";
import { renderWithProviders } from "#/core/testing/render";

vi.mock("#/core/infra/component/use-strata-key-bindings", () => ({
  useStrataKeyBindings: () => DEFAULT_KEY_BINDINGS,
}));
vi.mock("#/core/infra/component/layout/strata-scroll-column", () => ({
  strataScrollColumn: vi.fn(),
}));

function position(
  overrides: Partial<StrataColumnPosition> = {},
): StrataColumnPosition {
  return {
    number: 2,
    total: 5,
    hasPrevious: true,
    hasNext: false,
    go: vi.fn(),
    ...overrides,
  };
}

describe("ColumnHeader", () => {
  it("names the column, counts what it has, and scrolls it up from its title", async () => {
    renderWithProviders(
      <section data-strata-column>
        <ColumnHeader id="apps-header" title="Apps" count={12} />
      </section>,
    );

    const title = await screen.findByRole("button", { name: "Apps" });
    expect(document.querySelector("[data-strata-count]")!.textContent).toBe(
      "12",
    );
    fireEvent.click(title);
    expect(strataScrollColumn).toHaveBeenCalledWith(
      document.querySelector("[data-strata-column]"),
      "top",
    );
  });

  it("marks a split column as coming out of the one before", async () => {
    renderWithProviders(
      <ColumnHeader id="notes-header" title="Notes" kind="split" />,
    );

    expect(
      (await screen.findByRole("button", { name: /Notes/u })).textContent,
    ).toBe("↳ Notes");
  });

  it("says where the open item is in its list, and steps through it", async () => {
    const at = position();
    const { user } = renderWithProviders(
      <ColumnHeader id="app-header" title="Groceries" position={at} />,
    );

    expect(await screen.findByTitle("Item 2 of 5")).toBeTruthy();
    await user.click(screen.getByRole("button", { name: "Previous item" }));
    expect(at.go).toHaveBeenCalledWith(-1);
    expect(screen.getByRole("button", { name: "Next item" })).toBeDisabled();
  });

  it("has chips that do what they say, the live ones marked", async () => {
    const onClick = vi.fn();
    const { user } = renderWithProviders(
      <ColumnHeader
        id="apps-header"
        title="Apps"
        chips={[
          {
            id: "filter",
            label: "2 tags",
            title: "Filter by tag",
            live: true,
            onClick,
          },
        ]}
        controls={<button>Sort</button>}
      />,
    );

    const chip = await screen.findByRole("button", { name: "Filter by tag" });
    expect(chip.textContent).toBe("● 2 tags");
    await user.click(chip);
    expect(onClick).toHaveBeenCalledOnce();
    expect(screen.getByRole("button", { name: "Sort" })).toBeTruthy();
  });

  it("has facts, which are nothing to click", async () => {
    renderWithProviders(
      <ColumnHeader
        id="app-header"
        title="Groceries"
        chips={[
          {
            id: "status",
            label: "Working",
            title: "How far it is",
            live: true,
          },
          { id: "cost", label: "$1.00", title: "What it cost" },
        ]}
      />,
    );

    expect(await screen.findByTitle("How far it is")).toHaveTextContent(
      "Working",
    );
    expect(screen.getByText("$1.00")).toBeVisible();
    expect(screen.queryByRole("button", { name: /cost/u })).toBeNull();
  });

  it("has a menu and a close", async () => {
    const onSelect = vi.fn();
    const { user } = renderWithProviders(
      <ColumnHeader
        id="app-header"
        title="Groceries"
        menu={[{ id: "archive", label: "Archive", onSelect }]}
        close={{ to: "/apps", label: "Close", title: "Close the app" }}
      />,
    );

    await user.click(await screen.findByRole("button", { name: "Menu" }));
    await user.click(screen.getByRole("menuitem", { name: /Archive/u }));
    expect(onSelect).toHaveBeenCalledOnce();
    expect(screen.getByRole("link", { name: /Close/u })).toBeTruthy();
  });

  it("offers its menu and its steps as commands", async () => {
    const registry = new StrataCommandsRegistry();
    const register = vi.spyOn(registry, "register");
    const at = position();
    const onSelect = vi.fn();
    renderWithProviders(
      <StrataCommandsContext.Provider value={registry}>
        <ColumnHeader
          id="app-header"
          title="Groceries"
          position={at}
          menu={[{ id: "archive", label: "Archive", onSelect, danger: true }]}
        />
      </StrataCommandsContext.Provider>,
    );
    await screen.findByRole("button", { name: "Groceries" });

    const source = register.mock.calls[0][0];
    expect(source.element()).toBe(document.getElementById("app-header"));
    const commands = source.commands();
    expect(commands.map((it) => [it.id, it.disabled])).toEqual([
      ["position-previous", false],
      ["position-next", true],
      ["archive", false],
    ]);
    commands[0].run();
    expect(at.go).toHaveBeenCalledWith(-1);
    commands[2].run();
    expect(onSelect).toHaveBeenCalledOnce();
  });
});
