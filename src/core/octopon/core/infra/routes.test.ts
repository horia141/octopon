import { describe, expect, it } from "vitest";

import {
  extractBranchFromPath,
  extractTrunkFromPath,
} from "#/core/infra/routes";

describe("the parts of an address", () => {
  it.each([
    [
      "/app/organisations/12/apps/7/settings",
      "/app/organisations/12/apps",
      "/app/organisations/12/apps/7",
    ],
    [
      "/app/organisations/12/apps",
      "/app/organisations/12/apps",
      "/app/organisations/12/apps",
    ],
    ["/app/organisations/new", "/app/organisations", "/app/organisations/new"],
    ["/app/admin/3", "/app/admin", "/app/admin/3"],
    ["/app", "/app", "/app"],
  ])("of %s are %s and %s", (path, trunk, branch) => {
    expect(extractTrunkFromPath(path)).toBe(trunk);
    expect(extractBranchFromPath(path)).toBe(branch);
  });
});
