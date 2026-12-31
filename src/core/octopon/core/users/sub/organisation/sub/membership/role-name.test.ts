import { OrganisationRole } from "@octopon/webapi-client";
import { expect, it } from "vitest";

import { organisationRoleName } from "#/core/users/sub/organisation/sub/membership/role-name";

it("names each role", () => {
  expect(organisationRoleName(OrganisationRole.OWNER)).toBe("Owner");
  expect(organisationRoleName(OrganisationRole.MEMBER)).toBe("Member");
});
