import { Env } from "@octopon/webapi-client";
import { render, screen } from "@testing-library/react";
import { createMemoryRouter, data, RouterProvider } from "react-router";
import { describe, expect, it } from "vitest";

import { GlobalPropertiesContext } from "#/core/config-client";
import { makeRootErrorBoundary } from "#/core/infra/component/error-boundary";
import { Providers } from "#/core/testing/render";

const ErrorBoundary = makeRootErrorBoundary({
  notFound: () => "There is nothing here",
  error: () => "Could not load the page",
});

const SomePageErrorBoundary = makeRootErrorBoundary({
  error: () => "Could not load the page",
});

function show(
  thrown: unknown,
  env: Env = Env.PRODUCTION,
  Boundary = ErrorBoundary,
) {
  const router = createMemoryRouter([
    {
      path: "/",
      loader: () => {
        throw thrown;
      },
      Component: () => null,
      ErrorBoundary: () => (
        <GlobalPropertiesContext.Provider
          value={{ env } as React.ContextType<typeof GlobalPropertiesContext>}
        >
          <Providers>
            <Boundary />
          </Providers>
        </GlobalPropertiesContext.Provider>
      ),
    },
  ]);
  render(<RouterProvider router={router} />);
}

describe("makeRootErrorBoundary", () => {
  it("says what failed, with the details in development", async () => {
    show(data({ detail: "the database is gone" }, { status: 500 }), Env.LOCAL);

    expect(await screen.findByText("Could not load the page")).toBeTruthy();
    expect(screen.getByText(/the database is gone/u)).toBeTruthy();
  });

  it("gives the stack of an error in development", async () => {
    show(new Error("a bug"), Env.LOCAL);

    expect(await screen.findByText("a bug")).toBeTruthy();
    expect(screen.getByText(/^Error: a bug/u)).toBeTruthy();
  });

  it("keeps the details out of production", async () => {
    show(new Error("a bug"));

    expect(await screen.findByText("Could not load the page")).toBeTruthy();
    expect(screen.queryByText(/a bug/u)).toBeNull();
  });

  it("says when there is nothing at an address", async () => {
    show(data(null, { status: 404 }));

    expect(await screen.findByText("There is nothing here")).toBeTruthy();
  });

  it("says only that it failed, on a page with nothing to find", async () => {
    show(data(null, { status: 404 }), Env.PRODUCTION, SomePageErrorBoundary);

    expect(await screen.findByText("Could not load the page")).toBeTruthy();
  });

  it("says when it cannot tell what went wrong", async () => {
    show("a string");

    expect(await screen.findByText("Unknown error!")).toBeTruthy();
  });
});
