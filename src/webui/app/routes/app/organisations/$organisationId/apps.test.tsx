import { renderRoute } from "@octopon/core/testing/render";
import { screen } from "@testing-library/react";
import { expect, it } from "vitest";

import * as page from "~/routes/app/organisations/$organisationId/apps";

it("says that there are no apps yet", async () => {
  renderRoute(page, { path: "/app/organisations/12/apps" });

  expect(
    await screen.findByText(/There are no apps here yet/u),
  ).toBeInTheDocument();
});
