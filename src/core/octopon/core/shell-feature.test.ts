import { AppDistribution, AppPlatform, AppShell } from "@octopon/webapi-client";
import { expect, it } from "vitest";

import { hasShellFeature, ShellFeature } from "#/core/shell-feature";

it.each([
  [["native-sign-in", "newer"], true],
  [["newer"], false],
  [[], false],
])("%j has signing in through the phone: %s", (shellFeatures, has) => {
  expect(
    hasShellFeature(
      {
        clientVersion: "1.0.0",
        appShell: AppShell.MOBILE_CAPACITOR,
        appPlatform: AppPlatform.MOBILE_IOS,
        appDistribution: AppDistribution.APP_STORE,
        shellFeatures,
      },
      ShellFeature.NATIVE_SIGN_IN,
    ),
  ).toBe(has);
});
