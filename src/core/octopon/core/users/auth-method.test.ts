import { UserAuthMethod } from "@octopon/webapi-client";
import { expect, it } from "vitest";

import { authMethodName } from "#/core/users/auth-method";

it("names each way to sign in", () => {
  expect(authMethodName(UserAuthMethod.LOCAL)).toBe("Email and password");
  expect(authMethodName(UserAuthMethod.GOOGLE)).toBe("Google");
  expect(authMethodName(UserAuthMethod.APPLE)).toBe("Apple");
});
