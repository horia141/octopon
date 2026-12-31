import { describe, expect, it } from "vitest";

import { STRATA_COLUMNS_BOTTOM } from "#/core/infra/component/layout/strata-columns-bottom";

describe("STRATA_COLUMNS_BOTTOM", () => {
  it("is above the footer, and nothing when it is not there", () => {
    expect(STRATA_COLUMNS_BOTTOM).toContain("var(--strata-footer-height, 0px)");
  });
});
