import { OrganisationRole } from "@octopon/webapi-client";
import { renderHook } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import {
  organisationToOpen,
  useCurrentOrganisation,
} from "#/core/users/sub/organisation/current-organisation";

const ENGINES = {
  ref_id: "12",
  name: "Analytical Engines",
  role: OrganisationRole.OWNER,
};
const LOOMS = { ref_id: "13", name: "Looms", role: OrganisationRole.MEMBER };
const BOTH = [ENGINES, LOOMS];

describe("the organisation to open", () => {
  it.each([
    ["the one used last", BOTH, "13", LOOMS],
    ["the first, for who is not in that one anymore", BOTH, "77", ENGINES],
    ["the first, in another browser", BOTH, null, ENGINES],
    ["none, for who is in none", [], "13", null],
  ])("is %s", (_which, organisations, last, expected) => {
    expect(organisationToOpen(organisations, last)).toBe(expected);
  });
});

describe("the current organisation", () => {
  it("is the one of the page, and stays on a page that is in none", () => {
    const { result, rerender } = renderHook(
      (path) => useCurrentOrganisation(BOTH, path, "12"),
      { initialProps: "/app/organisations" },
    );
    expect(result.current).toBe(ENGINES);

    rerender("/app/organisations/13/apps");
    expect(result.current).toBe(LOOMS);

    rerender("/app/organisations");
    expect(result.current).toBe(LOOMS);
  });

  it("stays on a page of one that they are not in", () => {
    const { result } = renderHook(() =>
      useCurrentOrganisation(BOTH, "/app/organisations/77/apps", "13"),
    );

    expect(result.current).toBe(LOOMS);
  });
});
