// Shows a component as on a phone, where `useBigScreen` is false.
import { AppDistribution, AppPlatform, AppShell } from "@octopon/webapi-client";
import type { ReactNode } from "react";

import { FrontDoorInfoContext } from "#/core/infra/frontdoor-info-context";

export function OnAPhone(props: { children: ReactNode }) {
  return (
    <FrontDoorInfoContext.Provider
      value={{
        clientVersion: "1",
        appShell: AppShell.BROWSER,
        appPlatform: AppPlatform.MOBILE_IOS,
        appDistribution: AppDistribution.WEB,
        shellFeatures: [],
      }}
    >
      {props.children}
    </FrontDoorInfoContext.Provider>
  );
}
