import { render, screen } from "@testing-library/react";
import { createMemoryRouter, RouterProvider } from "react-router";
import { expect, it } from "vitest";

import { NestedOutlet } from "#/core/infra/component/layout/nested-outlet";
import {
  StrataSectionsContext,
  type StrataSectionsContextValue,
  useStrataSections,
} from "#/core/infra/component/strata-sections-context";

function Nested() {
  return <p>{useStrataSections() === null ? "alone" : "stacked"}</p>;
}

it("draws the nested panel apart from the stack it is in", async () => {
  const router = createMemoryRouter(
    [
      {
        path: "/apps",
        Component: () => (
          <StrataSectionsContext.Provider
            value={{ panelId: "x" } as StrataSectionsContextValue}
          >
            <NestedOutlet />
          </StrataSectionsContext.Provider>
        ),
        children: [{ path: "new", Component: Nested }],
      },
    ],
    { initialEntries: ["/apps/new"] },
  );
  render(<RouterProvider router={router} />);

  expect(await screen.findByText("alone")).toBeInTheDocument();
});
