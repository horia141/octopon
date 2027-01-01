import { AppDistribution, AppPlatform, AppShell } from "@octopon/webapi-client";
import { createContext } from "react";

import type { FrontDoorInfo } from "#/core/frontdoor.server";

export const FrontDoorInfoContext = createContext<FrontDoorInfo>({
  clientVersion: "FAKE-FAKE",
  appShell: AppShell.BROWSER,
  appPlatform: AppPlatform.DESKTOP_MACOS,
  appDistribution: AppDistribution.WEB,
  shellFeatures: [],
});
