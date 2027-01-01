import { loaderArgs } from "@octopon/core/testing/route-args";
import { locationOf } from "@octopon/core/testing/route-page";
import { expect, it } from "vitest";

import { loader } from "~/routes/app/organisations/$organisationId/about/index";

it("opens on the properties", () => {
  expect(
    locationOf(
      loader(
        loaderArgs("/app/organisations/12/about", { organisationId: "12" }),
      ),
    ),
  ).toBe("/app/organisations/12/about/properties");
});
