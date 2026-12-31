import { loaderArgs } from "@octopon/core/testing/route-args";
import { locationOf } from "@octopon/core/testing/route-page";
import { expect, it } from "vitest";

import { loader } from "~/routes/app/organisations/$organisationId/index";

it("opens on the apps", () => {
  expect(
    locationOf(
      loader(loaderArgs("/app/organisations/12", { organisationId: "12" })),
    ),
  ).toBe("/app/organisations/12/apps");
});
