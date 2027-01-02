import { act, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { StrataColumnKeyContext } from "#/core/infra/component/layout/strata-column-key-context";
import {
  type StrataColumnsApi,
  StrataColumnsContext,
} from "#/core/infra/component/layout/strata-columns-context";
import { StrataCommandsContext } from "#/core/infra/component/layout/strata-commands-context";
import { StrataCommandsRegistry } from "#/core/infra/component/layout/strata-commands-registry";
import { StrataHeaderSlotOutlet } from "#/core/infra/component/layout/strata-header-slot-outlet";
import { StrataSection } from "#/core/infra/component/strata-section";
import { StrataSectionStack } from "#/core/infra/component/strata-section-stack";
import { strataSplitKey } from "#/core/infra/strata/strata-columns-with-splits";
import { DEFAULT_KEY_BINDINGS } from "#/core/infra/strata/strata-key-defaults";
import { renderWithProviders } from "#/core/testing/render";

vi.mock("#/core/infra/component/use-strata-key-bindings", () => ({
  useStrataKeyBindings: () => DEFAULT_KEY_BINDINGS,
}));

function columnsApi(overrides: Partial<StrataColumnsApi> = {}) {
  return {
    splits: [],
    registerSplit: vi.fn(() => () => {}),
    splitHost: () => null,
    focusColumn: vi.fn(),
    ...overrides,
  } as unknown as StrataColumnsApi;
}

function inStack(ui: React.ReactNode, api = columnsApi()) {
  return (
    <StrataColumnsContext.Provider value={api}>
      <StrataColumnKeyContext.Provider value="app">
        <StrataSectionStack panelId="app">{ui}</StrataSectionStack>
      </StrataColumnKeyContext.Provider>
    </StrataColumnsContext.Provider>
  );
}

describe("StrataSection", () => {
  it("collapses in a stack, and keeps what is in it", async () => {
    const { user } = renderWithProviders(
      inStack(
        <StrataSection
          id="notes"
          title="Notes"
          summary="2 notes"
          split={{ size: 1 }}
        >
          The notes
        </StrataSection>,
      ),
    );

    await user.click(
      await screen.findByRole("button", { name: "Collapse Notes" }),
    );
    expect(await screen.findByText("The notes")).not.toBeVisible();
    expect(screen.getByText("2 notes")).toBeVisible();

    await user.click(screen.getByRole("button", { name: "Expand Notes" }));
    expect(await screen.findByText("The notes")).toBeVisible();
  });

  it("can be split out, and says so to the columns", async () => {
    const api = columnsApi();
    const { user } = renderWithProviders(
      inStack(
        <StrataSection id="notes" title="Notes" split={{ size: 1 }}>
          The notes
        </StrataSection>,
        api,
      ),
    );

    await user.click(
      await screen.findByRole("button", {
        name: "Split Notes into its own column",
      }),
    );
    expect(api.focusColumn).toHaveBeenCalledWith(strataSplitKey("notes"));
    expect(api.registerSplit).toHaveBeenCalledWith(
      expect.objectContaining({
        id: "notes",
        parentKey: "app",
        title: "Notes",
        size: 1,
      }),
      expect.any(Function),
    );
  });

  it("stands on its own where there are no columns", async () => {
    renderWithProviders(
      <StrataSection id="notes" title="Notes" split={{ size: 1 }}>
        The notes
      </StrataSection>,
    );

    expect(await screen.findByText("The notes")).toBeVisible();
    expect(screen.queryByRole("button", { name: /Split/u })).toBeNull();
  });

  it("offers how it is laid out as commands", async () => {
    const registry = new StrataCommandsRegistry();
    const register = vi.spyOn(registry, "register");
    const api = columnsApi();
    renderWithProviders(
      <StrataCommandsContext.Provider value={registry}>
        {inStack(
          <StrataSection id="notes" title="Notes" split={{ size: 1 }}>
            The notes
          </StrataSection>,
          api,
        )}
      </StrataCommandsContext.Provider>,
    );
    await screen.findByText("The notes");

    const commands = () => register.mock.calls[0][0].commands();
    expect(commands().map((it) => it.label)).toEqual(["Collapse", "Split out"]);
    act(() => commands()[0].run());
    await waitFor(() =>
      expect(screen.getByText("The notes")).not.toBeVisible(),
    );
    act(() => commands()[1].run());
    expect(api.focusColumn).toHaveBeenCalledWith(strataSplitKey("notes"));
  });

  it("draws its body in its column once split, and leaves a placeholder", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const registry = new StrataCommandsRegistry();
    const register = vi.spyOn(registry, "register");
    const api = columnsApi({
      splits: [{ id: "notes" }] as StrataColumnsApi["splits"],
      splitHost: () => host,
    });
    const { user } = renderWithProviders(
      <StrataCommandsContext.Provider value={registry}>
        <StrataHeaderSlotOutlet columnKey={strataSplitKey("notes")} />
        {inStack(
          <StrataSection
            id="notes"
            title="Notes"
            summary="2 notes"
            split={{ size: 1 }}
          >
            The notes
          </StrataSection>,
          api,
        )}
      </StrataCommandsContext.Provider>,
    );

    expect(host).toContainElement(await screen.findByText("The notes"));
    expect(await screen.findByText("2 notes")).toBeVisible();
    const commands = register.mock.calls[0][0].commands();
    expect(commands.map((it) => it.label)).toEqual(["Fold back"]);
    act(() => commands[0].run());
    expect(api.focusColumn).toHaveBeenCalledWith("app");

    await user.click(
      screen.getByRole("button", { name: /notes · in its own column/u }),
    );
    expect(api.focusColumn).toHaveBeenCalledWith(strataSplitKey("notes"));
    host.remove();
  });
});
