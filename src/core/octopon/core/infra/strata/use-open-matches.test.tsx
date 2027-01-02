import { render, screen } from "@testing-library/react";
import { createMemoryRouter, Outlet, RouterProvider } from "react-router";
import { expect, it } from "vitest";

import { DisplayType } from "#/core/infra/component/use-nested-entities";
import { useOpenMatches } from "#/core/infra/strata/use-open-matches";

function Open() {
  return <p>{["open", ...useOpenMatches().map(({ id }) => id)].join(" ")}</p>;
}

async function openWith(failing: string): Promise<string | null> {
  const route = (id: string, displayType?: DisplayType) => ({
    id,
    path: id,
    handle: { displayType },
    loader: () => {
      if (id === failing) {
        throw new Error("a bug");
      }
      return null;
    },
    Component: Outlet,
    ErrorBoundary: Open,
  });
  const router = createMemoryRouter(
    [
      {
        ...route("team"),
        children: [
          {
            ...route("apps", DisplayType.TRUNK),
            children: [
              {
                ...route("app", DisplayType.BRANCH),
                children: [
                  { ...route("files", DisplayType.LEAF), Component: Open },
                ],
              },
            ],
          },
        ],
      },
    ],
    { initialEntries: ["/team/apps/app/files"] },
  );
  render(<RouterProvider router={router} />);
  return (await screen.findByText(/^open/u)).textContent;
}

it.each([
  ["", "open team apps app files"],
  ["files", "open team apps app files"],
  ["app", "open team apps app"],
  ["apps", "open team apps"],
  // It has no column of its own.
  ["team", "open team apps"],
])("nothing is open inside of what did not load: %s", async (failing, open) => {
  expect(await openWith(failing)).toBe(open);
});

it("keeps what there is where nothing has a column", async () => {
  const router = createMemoryRouter(
    [
      {
        id: "home",
        path: "/",
        loader: () => {
          throw new Error("a bug");
        },
        ErrorBoundary: Open,
      },
    ],
    { initialEntries: ["/"] },
  );
  render(<RouterProvider router={router} />);

  expect(await screen.findByText("open home")).toBeVisible();
});
