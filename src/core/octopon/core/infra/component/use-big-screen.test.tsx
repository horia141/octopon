import { ThemeProvider } from "@mui/material";
import { AppDistribution, AppPlatform, AppShell } from "@octopon/webapi-client";
import { renderHook } from "@testing-library/react";
import type { ReactNode } from "react";
import { describe, expect, it } from "vitest";

import { buildStrataTheme } from "#/core/infra/component/strata-theme";
import { useBigScreen } from "#/core/infra/component/use-big-screen";
import { FrontDoorInfoContext } from "#/core/infra/frontdoor-info-context";

function on(appPlatform: AppPlatform) {
  function Wrapper({ children }: { children: ReactNode }) {
    return (
      <ThemeProvider theme={buildStrataTheme()}>
        <FrontDoorInfoContext.Provider
          value={{
            clientVersion: "1",
            appShell: AppShell.BROWSER,
            appPlatform,
            appDistribution: AppDistribution.WEB,
            shellFeatures: [],
          }}
        >
          {children}
        </FrontDoorInfoContext.Provider>
      </ThemeProvider>
    );
  }
  return Wrapper;
}

describe("useBigScreen", () => {
  it("lays a tablet out big and a phone small", () => {
    const big = (platform: AppPlatform) =>
      renderHook(() => useBigScreen(), { wrapper: on(platform) }).result
        .current;

    expect(big(AppPlatform.TABLET_IOS)).toBe(true);
    expect(big(AppPlatform.MOBILE_ANDROID)).toBe(false);
  });
});
