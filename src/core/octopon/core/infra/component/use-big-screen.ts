import { useMediaQuery, useTheme } from "@mui/material";
import { AppPlatform } from "@octopon/webapi-client";
import { useContext } from "react";

import { bigScreenFor } from "#/core/infra/big-screen";
import { FrontDoorInfoContext } from "#/core/infra/frontdoor-info-context";

export function useBigScreen(): boolean {
  const frontDoorInfo = useContext(FrontDoorInfoContext);
  const theme = useTheme();
  // A desktop browser is wide on the first paint. `useMediaQuery` otherwise
  // starts false and flips after hydration, and the page jumps under a click
  // that was aimed at the first layout.
  const wideWindow = useMediaQuery(theme.breakpoints.up("md"), {
    defaultMatches:
      frontDoorInfo.appPlatform === AppPlatform.DESKTOP_MACOS ||
      frontDoorInfo.appPlatform === AppPlatform.DESKTOP_WINDOWS ||
      frontDoorInfo.appPlatform === AppPlatform.DESKTOP_LINUX,
  });

  return bigScreenFor(frontDoorInfo, wideWindow);
}
