import AppsIcon from "@mui/icons-material/AppsOutlined";
import { act, fireEvent, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { EntityPanel } from "#/core/infra/component/layout/entity-panel";
import { ShellMenuContext } from "#/core/infra/component/shell/shell-menu-context";
import { renderWithProviders } from "#/core/testing/render";

describe("EntityPanel", () => {
  it("is a list named by the place it is in, with its count, and no close", async () => {
    renderWithProviders(
      <ShellMenuContext.Provider
        value={{
          entries: [
            { label: "Apps", to: "/app/organisations/12/apps", icon: AppsIcon },
          ],
          ownEntries: [],
          newEntries: [],
        }}
      >
        <EntityPanel kind="trunk" count={4}>
          <p>the apps</p>
        </EntityPanel>
      </ShellMenuContext.Provider>,
      { path: "/app/organisations/12/apps" },
    );

    expect(await screen.findByText("the apps")).toBeTruthy();
    expect(screen.getByRole("button", { name: "Apps" })).toBeTruthy();
    expect(document.querySelector("[data-strata-count]")!.textContent).toBe(
      "4",
    );
    expect(screen.queryByRole("link", { name: "Close" })).toBeNull();
    expect(document.getElementById("trunk-panel-form")).toBeNull();
  });

  it("is an entity with a name, which closes to where it came from", async () => {
    renderWithProviders(
      <EntityPanel
        kind="leaf"
        fakeKey="/app/organisations/12/apps/3"
        inputsEnabled
        title="Groceries"
        returnLocation="/app/organisations/12/apps"
        actions={<button type="button">Save</button>}
      >
        <p>the app</p>
      </EntityPanel>,
      { path: "/app/organisations/12/apps/3" },
    );

    expect(await screen.findByText("the app")).toBeTruthy();
    expect(screen.getByRole("button", { name: "Groceries" })).toBeTruthy();
    expect(
      screen.getByRole("link", { name: /Close/u }).getAttribute("href"),
    ).toBe("/app/organisations/12/apps");
    expect(document.getElementById("leaf-panel-form")).toContainElement(
      screen.getByRole("button", { name: "Save" }),
    );
  });

  it("offers what else can be done with it, and says what is so about it", async () => {
    const archive = vi.fn();
    const { user } = renderWithProviders(
      <EntityPanel
        kind="leaf"
        fakeKey="/app/organisations/12/apps/3"
        inputsEnabled
        title="Groceries"
        chips={[
          {
            id: "archived",
            label: "archived",
            title: "Archived",
            onClick: () => {},
          },
        ]}
        menu={[{ id: "archive", label: "Archive", onSelect: archive }]}
        returnLocation="/app/organisations/12/apps"
      >
        <p>the app</p>
      </EntityPanel>,
      { path: "/app/organisations/12/apps/3" },
    );

    expect(await screen.findByText("archived")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Menu" }));
    await user.click(screen.getByRole("menuitem", { name: /Archive/u }));

    expect(archive).toHaveBeenCalledOnce();
  });

  it("has no header of its own when disabled", async () => {
    renderWithProviders(
      <EntityPanel
        kind="leaflet"
        fakeKey="/app/organisations/12/apps/3/side"
        inputsEnabled
        disabled
      >
        <p>the side</p>
      </EntityPanel>,
      { path: "/app/organisations/12/apps/3/side" },
    );

    expect(await screen.findByText("the side")).toBeTruthy();
    expect(document.getElementById("leaf-panel-form")).toBeNull();
    expect(document.getElementById("leaflet-panel")).not.toBeNull();
  });

  it("puts the keyboard in the name of what it makes", async () => {
    renderWithProviders(
      <EntityPanel
        kind="leaf"
        fakeKey="/app/organisations/12/apps/new"
        inputsEnabled
        returnLocation="/app/organisations/12/apps"
      >
        <input name="name" aria-label="Name" />
      </EntityPanel>,
      { path: "/app/organisations/12/apps/new" },
    );

    const name = await screen.findByLabelText("Name");
    await waitFor(() => expect(document.activeElement).toBe(name));
    expect(name.getAttribute("autocomplete")).toBe("off");
  });

  it("keeps where it was scrolled to and what the keyboard was on", async () => {
    renderWithProviders(
      <section data-strata-column>
        <EntityPanel
          kind="leaf"
          fakeKey="/app/organisations/12/apps/3"
          inputsEnabled
          returnLocation="/app/organisations/12/apps"
        >
          <div data-strata-section="runs" tabIndex={-1}>
            the runs
          </div>
        </EntityPanel>
      </section>,
      { path: "/app/organisations/12/apps/3" },
    );
    const runs = await screen.findByText("the runs");
    const content = document.getElementById("leaf-panel-content")!;

    content.scrollTop = 120;
    fireEvent.scroll(content);
    expect(
      window.sessionStorage.getItem("scroll:/app/organisations/12/apps/3"),
    ).toBe("120");

    act(() => runs.focus());
    expect(
      JSON.parse(
        window.sessionStorage.getItem("nav:/app/organisations/12/apps/3")!,
      ),
    ).toEqual({ section: "runs", item: null });
    expect(runs).toHaveAttribute("data-strata-remembered");

    // Drawn again without the mark, it gets it back.
    runs.removeAttribute("data-strata-remembered");
    content.append(document.createElement("p"));
    await waitFor(() => expect(runs).toHaveAttribute("data-strata-remembered"));
  });
});
