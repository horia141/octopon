import { screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { StrataBarContext } from "#/core/infra/component/layout/strata-bar-context";
import { StrataColumnKeyContext } from "#/core/infra/component/layout/strata-column-key-context";
import { strataMenuActionsOf } from "#/core/infra/component/layout/strata-menu-actions";
import {
  ActionMultipleSpread,
  ActionSingle,
  ButtonSingle,
  FilterFewOptionsCompact,
  FilterFewOptionsSpread,
  FilterManyOptions,
  FilterOptionSeparator,
  NavMultipleCompact,
  NavMultipleSpread,
  NavSeparator,
  NavSingle,
  SectionActions,
  type ActionDesc,
} from "#/core/infra/component/section-actions";
import { StrataSectionFormContext } from "#/core/infra/component/strata-section-form-context";
import { OnAPhone } from "#/core/testing/on-a-phone";
import { renderWithProviders } from "#/core/testing/render";

function show(
  actions: ActionDesc[],
  options: {
    inputsEnabled?: boolean;
    formId?: string;
    path?: string;
    phone?: boolean;
  } = {},
) {
  const ui = (
    <SectionActions
      id="apps-actions"
      inputsEnabled={options.inputsEnabled ?? true}
      actions={actions}
    />
  );
  return renderWithProviders(
    options.formId === undefined ? (
      ui
    ) : (
      <StrataSectionFormContext.Provider value={options.formId}>
        {ui}
      </StrataSectionFormContext.Provider>
    ),
    {
      path: options.path ?? "/apps",
      routes: [{ path: "/apps/new", Component: () => <p>new app</p> }],
      wrapper: options.phone ? OnAPhone : undefined,
    },
  );
}

describe("SectionActions", () => {
  it("leads to a page", async () => {
    const { user } = show([NavSingle({ text: "New", link: "/apps/new" })]);

    await user.click(await screen.findByRole("link", { name: "New" }));
    expect(await screen.findByText("new app")).toBeTruthy();
  });

  it("sends an intent with the form of its section", async () => {
    show(
      [
        ActionSingle({ text: "Save", value: "update" }),
        ActionMultipleSpread({
          actions: [
            ActionSingle({ text: "Done", value: "done" }),
            ActionSingle({ text: "Skip", value: "skip", form: "other" }),
          ],
        }),
      ],
      { formId: "details-form" },
    );

    const save = await screen.findByRole("button", { name: "Save" });
    expect(save).toHaveAttribute("type", "submit");
    expect(save).toHaveAttribute("name", "intent");
    expect(save).toHaveAttribute("value", "update");
    expect(save).toHaveAttribute("form", "details-form");
    expect(screen.getByRole("button", { name: "Done" })).toHaveAttribute(
      "form",
      "details-form",
    );
    expect(screen.getByRole("button", { name: "Skip" })).toHaveAttribute(
      "form",
      "other",
    );
  });

  it("does what a button says, and nothing while inputs are off", async () => {
    const onClick = vi.fn();
    const { user, unmount } = show([ButtonSingle({ text: "Copy", onClick })]);

    await user.click(await screen.findByRole("button", { name: "Copy" }));
    expect(onClick).toHaveBeenCalledOnce();
    unmount();

    show([ButtonSingle({ text: "Copy", onClick })], { inputsEnabled: false });
    expect(await screen.findByRole("button", { name: "Copy" })).toBeDisabled();
  });

  it("lays out several places side by side", async () => {
    show([
      NavMultipleSpread({
        navs: [
          NavSingle({ text: "List", link: "/apps" }),
          NavSeparator(),
          NavSingle({ text: "Board", link: "/apps/board" }),
        ],
      }),
    ]);

    expect(await screen.findByRole("link", { name: "List" })).toBeTruthy();
    expect(screen.getByRole("link", { name: "Board" })).toBeTruthy();
  });

  it("folds several places into a menu, the highlighted one in front", async () => {
    const { user } = show([
      NavMultipleCompact({
        navs: [
          NavSingle({ text: "List", link: "/apps" }),
          NavSingle({ text: "Board", link: "/apps/board", highlight: true }),
        ],
      }),
    ]);

    expect(await screen.findByRole("link", { name: "Board" })).toBeTruthy();
    const more = screen.getByRole("button", { name: "More places" });
    expect(more).toHaveAttribute("aria-expanded", "false");
    await user.click(more);
    expect(more).toHaveAttribute("aria-expanded", "true");
    expect(screen.getByRole("menuitem", { name: "List" })).toHaveAttribute(
      "href",
      "/apps",
    );
  });

  it("filters by one of a few options, the chosen one on", async () => {
    const onSelect = vi.fn();
    const { user } = show([
      FilterFewOptionsSpread(
        "Period",
        "daily",
        [
          { value: "daily", text: "Daily" },
          { value: "weekly", text: "Weekly" },
        ],
        onSelect,
      ),
    ]);

    const daily = await screen.findByRole("button", { name: "Daily" });
    expect(daily.className).toContain("contained");
    await user.click(screen.getByRole("button", { name: "Weekly" }));
    expect(onSelect).toHaveBeenCalledWith("weekly");
  });

  it("hides a filter with a single option to choose", async () => {
    show([
      ButtonSingle({ text: "Copy", onClick: () => {} }),
      FilterFewOptionsSpread(
        "Period",
        "daily",
        [{ value: "daily", text: "Daily" }],
        () => {},
      ),
    ]);

    await screen.findByRole("button", { name: "Copy" });
    expect(screen.queryByRole("button", { name: "Daily" })).toBeNull();
  });

  it("filters by one of a few options from a select", async () => {
    const onSelect = vi.fn();
    const { user } = show([
      FilterFewOptionsCompact(
        "Period",
        "daily",
        [
          { value: "daily", text: "Daily" },
          { value: "weekly", text: "Weekly" },
        ],
        onSelect,
      ),
    ]);

    await user.click(await screen.findByRole("combobox", { name: "Period" }));
    await user.click(screen.getByRole("option", { name: "Weekly" }));
    expect(onSelect).toHaveBeenCalledWith("weekly");
  });

  it("filters by any of many options", async () => {
    const onSelect = vi.fn();
    const { user } = show([
      FilterManyOptions(
        "Tags",
        [
          { value: "health", text: "Health" },
          FilterOptionSeparator(),
          { value: "work", text: "Work" },
        ],
        ["health"],
        onSelect,
      ),
    ]);

    const field = await screen.findByRole("combobox", { name: "Tags" });
    await user.click(field);
    const listbox = screen.getByRole("listbox");
    await user.click(within(listbox).getByRole("option", { name: /Work/u }));
    expect(onSelect).toHaveBeenCalledWith(["health", "work"]);
  });

  it("drops the separators at the ends of a menu and the ones next to each other", async () => {
    const { user } = show([
      NavMultipleCompact({
        navs: [
          NavSeparator(),
          NavSingle({ text: "List", link: "/apps" }),
          NavSeparator(),
          NavSeparator(),
          NavSingle({ text: "Board", link: "/apps/board" }),
          NavSeparator(),
        ],
      }),
    ]);

    await user.click(
      await screen.findByRole("button", { name: "More places" }),
    );
    const menu = screen.getByRole("menu");
    expect(
      within(menu)
        .getAllByRole("menuitem")
        .map((item) => item.textContent),
    ).toEqual(["List", "Board"]);
    expect(within(menu).getAllByRole("separator")).toHaveLength(1);
  });

  it("closes the menu of places on a click elsewhere", async () => {
    const { user } = show([
      ButtonSingle({ text: "Copy", onClick: () => {} }),
      NavMultipleCompact({
        navs: [
          NavSingle({ text: "List", link: "/apps" }),
          NavSingle({ text: "Board", link: "/apps/board" }),
        ],
      }),
    ]);

    const more = await screen.findByRole("button", { name: "More places" });
    await user.click(more);
    expect(more).toHaveAttribute("aria-expanded", "true");
    await user.click(screen.getByRole("button", { name: "Copy" }));
    expect(more).toHaveAttribute("aria-expanded", "false");
  });

  it("shortens a long label on a phone, but not a short one", async () => {
    show(
      [
        ButtonSingle({ text: "Archive everything", onClick: () => {} }),
        ButtonSingle({ text: "Copy", onClick: () => {} }),
      ],
      { phone: true },
    );

    expect(
      await screen.findByRole("button", { name: "Archiv..." }),
    ).toBeTruthy();
    expect(screen.getByRole("button", { name: "Copy" })).toBeTruthy();
  });

  it("puts what its bar has no room for in the menu of the column", async () => {
    const copy = vi.fn();
    const inTheMenu = () =>
      strataMenuActionsOf("col").flatMap((group) => group.commands);
    const { unmount } = renderWithProviders(
      <StrataColumnKeyContext.Provider value="col">
        <StrataBarContext.Provider value={{ folded: 1, title: "Members" }}>
          <SectionActions
            id="members-actions"
            inputsEnabled
            actions={[
              ActionSingle({ text: "Invite somebody", value: "invite" }),
              ButtonSingle({ text: "Copy", onClick: copy }),
            ]}
            extraActions={[ActionSingle({ text: "Leave", value: "leave" })]}
          />
        </StrataBarContext.Provider>
      </StrataColumnKeyContext.Provider>,
      { wrapper: OnAPhone },
    );

    // A bar folds its controls, and so does not shorten them.
    expect(
      await screen.findByRole("button", { name: "Invite somebody" }),
    ).toBeTruthy();
    expect(screen.queryByRole("button", { name: "Copy" })).toBeNull();
    expect(inTheMenu().map((command) => command.label)).toEqual([
      "Copy",
      "Leave",
    ]);
    inTheMenu()[0].run();
    expect(copy).toHaveBeenCalledOnce();

    unmount();
    expect(inTheMenu()).toEqual([]);
  });
});
