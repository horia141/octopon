import { describe, expect, it } from "vitest";

import { DisplayType } from "#/core/infra/component/use-nested-entities";
import {
  strataCrumbs,
  type StrataCrumbMatch,
} from "#/core/infra/strata/strata-crumbs";
import type { StrataLabelInput } from "#/core/infra/strata/strata-label";

function match(
  id: string,
  pathname: string,
  handle: unknown = undefined,
  loaderData: unknown = undefined,
): StrataCrumbMatch {
  return { id, pathname, params: {}, loaderData, handle };
}

const APP_LABEL = (input: StrataLabelInput) =>
  (input.loaderData as { app: { name: string } } | undefined)?.app.name ?? null;

const APPS = "/app/organisations/12/apps";

describe("strataCrumbs", () => {
  it("has a part for each route with a label, not for layout routes", () => {
    const crumbs = strataCrumbs([
      match("root", "/"),
      match("routes/app/organisations/12", "/app/organisations/12"),
      match("apps/apps", APPS),
      match("apps/apps", `${APPS}/apps`, {
        displayType: DisplayType.TRUNK,
        label: "Apps",
      }),
      match(
        "apps/apps/$id",
        `${APPS}/apps/3`,
        {
          displayType: DisplayType.LEAF,
          label: ({ loaderData }: { loaderData: unknown }) =>
            (loaderData as { app: { name: string } }).app.name,
        },
        { app: { name: "Groceries" } },
      ),
    ]);
    expect(crumbs.map((crumb) => crumb.label)).toEqual(["Apps", "Groceries"]);
  });

  it("says the app once, not as the app and its list", () => {
    const labels = strataCrumbs([
      match("apps/apps", APPS),
      match("apps/apps", `${APPS}/apps`, {
        displayType: DisplayType.TRUNK,
        label: "Apps",
      }),
    ]).map((crumb) => crumb.label);
    expect(labels).toEqual(["Apps"]);
  });

  it("gives each part to the panel that is its route", () => {
    const crumbs = strataCrumbs([
      match("trunk", `${APPS}/apps`, {
        displayType: DisplayType.TRUNK,
        label: "Apps",
      }),
      match("leaf", `${APPS}/apps/3`, {
        displayType: DisplayType.LEAF,
        label: "App",
      }),
      match("leaflet", `${APPS}/apps/3/new`, {
        displayType: DisplayType.LEAFLET,
        label: "New",
      }),
    ]);
    expect(crumbs.map((crumb) => crumb.owner)).toEqual([0, 1, 2]);
  });

  it("gives a part that is no panel to the next panel, or the last", () => {
    const before = strataCrumbs([
      match("group", "/app/organisations/12/g", { label: "Group" }),
      match("trunk", "/app/organisations/12/g/list", {
        displayType: DisplayType.TRUNK,
        label: "List",
      }),
    ]);
    expect(before.map((crumb) => crumb.owner)).toEqual([0, 0]);
    const after = strataCrumbs([
      match("trunk", "/app/organisations/12/g", {
        displayType: DisplayType.TRUNK,
        label: "List",
      }),
      match("tail", "/app/organisations/12/g/t", { label: "Tail" }),
    ]);
    expect(after.map((crumb) => crumb.owner)).toEqual([0, 0]);
  });

  it("has no column for a part when there are no panels", () => {
    expect(
      strataCrumbs([match("x", "/app/organisations/12/x", { label: "X" })]).map(
        (crumb) => crumb.owner,
      ),
    ).toEqual([-1]);
  });

  it("falls back to what the url ends with when a label cannot be said", () => {
    const crumbs = strataCrumbs([
      match("leaf", `${APPS}/apps/3`, {
        displayType: DisplayType.LEAF,
        label: () => null,
      }),
    ]);
    expect(crumbs[0].label).toBe("3");
  });

  it("works out the label of an entity from what it loaded", () => {
    const [crumb] = strataCrumbs([
      match(
        "leaf",
        `${APPS}/apps/3`,
        { displayType: DisplayType.LEAF, label: APP_LABEL },
        { allTags: [], app: { ref_id: "3", name: "Groceries" } },
      ),
    ]);
    expect(crumb.label).toBe("Groceries");
  });

  it("says what the address ends with when the data is not there", () => {
    const [crumb] = strataCrumbs([
      match("leaf", `${APPS}/apps/3`, {
        displayType: DisplayType.LEAF,
        label: APP_LABEL,
      }),
    ]);
    expect(crumb.label).toBe("3");
  });
});
