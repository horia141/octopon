// @vitest-environment node
import { locationOf } from "@octopon/core/testing/route-page";
import { expect, it } from "vitest";

import { loader } from "~/routes/index";

it("the first page goes to the app", async () => {
  expect(locationOf(await loader())).toBe("/app");
});
