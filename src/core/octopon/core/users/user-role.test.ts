import { UserRole } from "@octopon/webapi-client";
import { expect, it } from "vitest";

import { userRoleName } from "#/core/users/user-role";

it("names each role", () => {
  expect(userRoleName(UserRole.ADMIN)).toBe("Admin");
  expect(userRoleName(UserRole.STANDARD)).toBe("Standard");
});
