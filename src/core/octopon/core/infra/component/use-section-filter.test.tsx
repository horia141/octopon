import { act, render, screen } from "@testing-library/react";
import { useEffect } from "react";
import { createMemoryRouter, Outlet, RouterProvider } from "react-router";
import { describe, expect, it } from "vitest";
import { z } from "zod";

import {
  useSectionFilters,
  useSectionFiltersPreservedTo,
  useSectionFiltersPreserver,
} from "#/core/infra/component/use-section-filter";

const FILTERS = z.object({
  view: z.enum(["list", "board"]).default("list"),
  tags: z.array(z.string()).default([]),
});

// What the list was given, the last time it was drawn.
const given: {
  setFilters: (update: { view?: "list" | "board"; tags?: string[] }) => void;
  preserve: (to: string) => string;
} = { setFilters: () => {}, preserve: (to) => to };

function List() {
  const [filters, set] = useSectionFilters("apps", FILTERS, {
    tags: ["daily"],
  });
  const preserve = useSectionFiltersPreserver();
  useEffect(() => {
    given.setFilters = set;
    given.preserve = preserve;
  });
  const toApp = useSectionFiltersPreservedTo("/apps/3");
  const toNothing = useSectionFiltersPreservedTo(undefined);
  return (
    <>
      <p>
        {filters.view} {filters.tags.join(",")}
      </p>
      <p>to: {toApp}</p>
      <p>nothing: {String(toNothing)}</p>
      <Outlet />
    </>
  );
}

function start(at: string) {
  const router = createMemoryRouter(
    [{ path: "/apps", Component: List, children: [{ path: ":id" }] }],
    { initialEntries: [at] },
  );
  render(<RouterProvider router={router} />);
  return router;
}

describe("the filters of a section", () => {
  it("are read from the url, with the defaults for what it does not say", async () => {
    start("/apps?apps[view]=board");

    expect(await screen.findByText("board daily")).toBeTruthy();
  });

  it("are written back to the url in place", async () => {
    const router = start("/apps");
    await screen.findByText("list daily");

    await act(async () => {
      given.setFilters({ view: "board", tags: ["weekly"] });
    });

    expect(screen.getByText("board weekly")).toBeTruthy();
    expect(router.state.historyAction).toBe("REPLACE");
    expect(
      new URLSearchParams(router.state.location.search).get("apps[view]"),
    ).toBe("board");
  });

  it("are carried over to where the panel stays on screen", async () => {
    start("/apps?apps[view]=board");
    await screen.findByText("board daily");

    expect(screen.getByText(/^to: /u).textContent).toBe(
      "to: /apps/3?apps%5Bview%5D=board",
    );
    expect(screen.getByText("nothing: undefined")).toBeTruthy();
    expect(given.preserve("/apps/4")).toBe("/apps/4?apps%5Bview%5D=board");
    expect(given.preserve("/elsewhere")).toBe("/elsewhere");
  });
});
