import { describe, expect, it } from "vitest";

import { strataLastSegment } from "#/core/infra/strata/strata-last-segment";

describe("strataLastSegment", () => {
  it("is the last part of the path, past any trailing slash", () => {
    expect(strataLastSegment("/app/organisations/12/apps/3")).toBe("3");
    expect(strataLastSegment("/app/organisations/12/apps/3/")).toBe("3");
    expect(strataLastSegment("/")).toBe("");
  });
});
