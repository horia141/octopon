import type { ShouldRevalidateFunctionArgs } from "react-router";
import { describe, expect, it, vi } from "vitest";
import { z } from "zod";

import {
  ignoringSectionFilterChanges,
  isSectionFilterParam,
  readSectionFilters,
  searchWithoutSectionFilters,
  sectionFilterBoolean,
  sectionFilterPanelOf,
  sectionFilterParam,
  standardShouldRevalidate,
  withSectionFiltersPreserved,
  writeSectionFilters,
} from "#/core/infra/section-filters";

const APPS = "/app/organisations/12/apps";

function args(
  from: string,
  to: string,
  overrides: Partial<ShouldRevalidateFunctionArgs> = {},
): ShouldRevalidateFunctionArgs {
  return {
    currentUrl: new URL(from, "https://site.example"),
    currentParams: {},
    nextUrl: new URL(to, "https://site.example"),
    nextParams: {},
    defaultShouldRevalidate: true,
    ...overrides,
  } as ShouldRevalidateFunctionArgs;
}

function guarded() {
  const inner = vi.fn(() => true);
  return { inner, shouldRevalidate: ignoringSectionFilterChanges(inner) };
}

function q(filters: Record<string, string | string[]>): string {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(filters)) {
    for (const v of Array.isArray(value) ? value : [value]) {
      params.append(key, v);
    }
  }
  return `?${params.toString()}`;
}

describe("sectionFilterParam", () => {
  it("names a filter by its panel and its name", () => {
    expect(sectionFilterParam("apps", "view")).toBe("apps[view]");
  });

  it("refuses ids which would not read back", () => {
    expect(() => sectionFilterParam("My Apps", "view")).toThrow();
    expect(() => sectionFilterParam("apps", "vi[ew]")).toThrow();
  });

  it("reads the panel back out of the param", () => {
    expect(sectionFilterPanelOf("apps[view]")).toBe("apps");
    expect(sectionFilterPanelOf("eventRefId")).toBeUndefined();
    expect(isSectionFilterParam("app[group-visibility]")).toBe(true);
    expect(isSectionFilterParam("page")).toBe(false);
  });
});

describe("searchWithoutSectionFilters", () => {
  it("drops filters and ignores ordering", () => {
    expect(
      searchWithoutSectionFilters(
        new URLSearchParams("b=2&apps%5Bview%5D=list&a=1"),
      ),
    ).toBe(searchWithoutSectionFilters(new URLSearchParams("a=1&b=2")));
  });
});

describe("withSectionFiltersPreserved", () => {
  const panelPaths = new Map([
    ["apps", APPS],
    ["app", `${APPS}/1`],
  ]);
  const current = new URLSearchParams(
    q({
      "apps[view]": "list",
      "apps[tags]": ["t1", "t2"],
      "app[runs-view]": "list",
      other: "x",
    }),
  );

  it("carries the filters of a panel into a panel opened under it", () => {
    const to = withSectionFiltersPreserved(`${APPS}/2`, current, panelPaths);
    const url = new URL(to, "https://x");
    expect(url.pathname).toBe(`${APPS}/2`);
    expect(url.searchParams.get("apps[view]")).toBe("list");
    expect(url.searchParams.getAll("apps[tags]")).toEqual(["t1", "t2"]);
    // The panel of the other app won't be on screen there.
    expect(url.searchParams.has("app[runs-view]")).toBe(false);
    // Non-filter params are the link's own business.
    expect(url.searchParams.has("other")).toBe(false);
  });

  it("carries them back when closing a panel", () => {
    const url = new URL(
      withSectionFiltersPreserved(APPS, current, panelPaths),
      "https://x",
    );
    expect(url.searchParams.get("apps[view]")).toBe("list");
  });

  it("leaves links to elsewhere alone", () => {
    expect(
      withSectionFiltersPreserved(
        "/app/organisations/12/apps-archive",
        current,
        panelPaths,
      ),
    ).toBe("/app/organisations/12/apps-archive");
    expect(
      withSectionFiltersPreserved("/app/organisations/12", current, panelPaths),
    ).toBe("/app/organisations/12");
    expect(withSectionFiltersPreserved("new", current, panelPaths)).toBe("new");
  });

  it("keeps what the link already says about a filter", () => {
    const url = new URL(
      withSectionFiltersPreserved(
        `${APPS}/2?apps%5Bview%5D=timeline#here`,
        current,
        panelPaths,
      ),
      "https://x",
    );
    expect(url.searchParams.getAll("apps[view]")).toEqual(["timeline"]);
    expect(url.hash).toBe("#here");
  });
});

describe("standardShouldRevalidate", () => {
  it("loads a page again as always, but not for its filters", () => {
    const filtered = `${APPS}${q({ "apps[view]": "list" })}`;
    expect(standardShouldRevalidate(args(APPS, filtered))).toBe(false);
    expect(standardShouldRevalidate(args(APPS, APPS))).toBe(true);
    expect(
      standardShouldRevalidate(
        args(APPS, APPS, { defaultShouldRevalidate: false }),
      ),
    ).toBe(false);
  });
});

describe("ignoringSectionFilterChanges", () => {
  it("doesn't reload a page when only its filters change", () => {
    const { shouldRevalidate, inner } = guarded();
    expect(
      shouldRevalidate(args(APPS, `${APPS}${q({ "apps[view]": "list" })}`)),
    ).toBe(false);
    expect(inner).not.toHaveBeenCalled();
  });

  it("doesn't reload a page when a panel opens under it without its filters", () => {
    const { shouldRevalidate } = guarded();
    expect(
      shouldRevalidate(
        args(`${APPS}${q({ "apps[view]": "list" })}`, `${APPS}/1`, {
          nextParams: { id: "1" },
        }),
      ),
    ).toBe(false);
  });

  it("asks when a param shared by both places changed", () => {
    const { shouldRevalidate, inner } = guarded();
    expect(
      shouldRevalidate(
        args(`${APPS}/1${q({ "app[x]": "y" })}`, `${APPS}/2`, {
          currentParams: { id: "1" },
          nextParams: { id: "2" },
        }),
      ),
    ).toBe(true);
    expect(inner).toHaveBeenCalled();
  });

  it("asks when anything other than a filter changed", () => {
    const { shouldRevalidate, inner } = guarded();
    shouldRevalidate(args(APPS, `${APPS}?page=2`));
    expect(inner).toHaveBeenCalled();
  });

  it("lets actions, and revalidator calls, through", () => {
    const { shouldRevalidate, inner } = guarded();
    const filtered = `${APPS}${q({ "apps[view]": "list" })}`;
    shouldRevalidate(args(APPS, filtered, { formMethod: "POST" }));
    shouldRevalidate(args(filtered, filtered));
    expect(inner).toHaveBeenCalledTimes(2);
  });
});

enum View {
  LIST = "list",
  TIMELINE = "timeline",
}

const FILTERS = z.object({
  view: z.nativeEnum(View).default(View.TIMELINE),
  groupBy: z.nativeEnum(View).nullable(),
  tags: z.array(z.string()).default([]),
  done: z.array(sectionFilterBoolean).default([]),
});

describe("readSectionFilters", () => {
  it("falls back to the defaults when nothing is in the URL", () => {
    expect(readSectionFilters(new URLSearchParams(), "p", FILTERS)).toEqual({
      view: View.TIMELINE,
      groupBy: null,
      tags: [],
      done: [],
    });
  });

  it("reads each filter from its kebab-case param", () => {
    const search = new URLSearchParams(
      q({
        "p[view]": "list",
        "p[group-by]": "timeline",
        "p[tags]": ["a", "b", "a"],
        "p[done]": ["true", "false"],
        "other[view]": "list",
      }),
    );
    expect(readSectionFilters(search, "p", FILTERS)).toEqual({
      view: View.LIST,
      groupBy: View.TIMELINE,
      tags: ["a", "b"],
      done: [true, false],
    });
  });

  it("drops what a schema refuses", () => {
    const search = new URLSearchParams(
      q({ "p[view]": "nope", "p[done]": ["maybe", "true"] }),
    );
    const filters = readSectionFilters(search, "p", FILTERS);
    expect(filters.view).toBe(View.TIMELINE);
    expect(filters.done).toEqual([true]);
  });

  it("takes defaults known only at the time of reading", () => {
    const schema = z.object({ view: z.nativeEnum(View) });
    expect(
      readSectionFilters(new URLSearchParams(), "p", schema, {
        view: View.LIST,
      }).view,
    ).toBe(View.LIST);
    expect(() =>
      readSectionFilters(new URLSearchParams(), "p", schema),
    ).toThrow();
  });
});

describe("writeSectionFilters", () => {
  it("writes the filters it's given and leaves every other param", () => {
    const result = writeSectionFilters(
      new URLSearchParams(q({ keep: "1", "p[tags]": "old" })),
      "p",
      FILTERS,
      { view: View.LIST, tags: ["a", "b"], done: [false] },
    );
    expect(result.get("keep")).toBe("1");
    expect(result.get("p[view]")).toBe("list");
    expect(result.getAll("p[tags]")).toEqual(["a", "b"]);
    expect(result.getAll("p[done]")).toEqual(["false"]);
    expect(readSectionFilters(result, "p", FILTERS)).toEqual({
      view: View.LIST,
      groupBy: null,
      tags: ["a", "b"],
      done: [false],
    });
  });

  it("takes out filters set back to their default", () => {
    const result = writeSectionFilters(
      new URLSearchParams(
        q({ "p[view]": "list", "p[group-by]": "list", "p[tags]": "a" }),
      ),
      "p",
      FILTERS,
      { view: View.TIMELINE, groupBy: null, tags: [] },
    );
    expect(result.toString()).toBe("");
  });

  it("compares against defaults known only at the time of writing", () => {
    const schema = z.object({ view: z.nativeEnum(View) });
    const defaults = { view: View.LIST };
    expect(
      writeSectionFilters(
        new URLSearchParams(),
        "p",
        schema,
        { view: View.LIST },
        defaults,
      ).toString(),
    ).toBe("");
    expect(
      writeSectionFilters(
        new URLSearchParams(),
        "p",
        schema,
        { view: View.TIMELINE },
        defaults,
      ).get("p[view]"),
    ).toBe("timeline");
  });
});
