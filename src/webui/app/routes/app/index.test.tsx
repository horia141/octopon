import { renderRoute } from "@octopon/core/testing/render";
import { screen } from "@testing-library/react";
import { expect, it } from "vitest";

import * as page from "~/routes/app/index";

it("says that there is no organisation, and why that matters", async () => {
  renderRoute(page, { path: "/app" });

  expect(
    await screen.findByText(/Apps belong to an organisation/u),
  ).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Start" })).toBeInTheDocument();
});
