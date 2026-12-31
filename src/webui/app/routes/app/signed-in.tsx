import { Box, useMediaQuery, useTheme } from "@mui/material";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { makeRootErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { NestedOutlet } from "@octopon/core/infra/component/layout/nested-outlet";
import { StrataColumnsShell } from "@octopon/core/infra/component/layout/strata-columns-shell";
import { NavigationProgress } from "@octopon/core/infra/component/navigation-progress";
import { StrataBreadcrumb } from "@octopon/core/infra/component/shell/strata-breadcrumb";
import { StrataColumnMap } from "@octopon/core/infra/component/shell/strata-column-map";
import { StrataDrawer } from "@octopon/core/infra/component/shell/strata-drawer";
import { StrataPhoneLead } from "@octopon/core/infra/component/shell/strata-phone-lead";
import { StrataRail } from "@octopon/core/infra/component/shell/strata-rail";
import { SmartAppBar } from "@octopon/core/infra/component/smart-appbar";
import { strataSize } from "@octopon/core/infra/component/strata-tokens";
import { Title } from "@octopon/core/infra/component/title";
import { useBigScreen } from "@octopon/core/infra/component/use-big-screen";
import {
  readExpandedRail,
  useExpandedRail,
} from "@octopon/core/infra/component/use-expanded-rail";
import { TopLevelInfoContext } from "@octopon/core/infra/top-level-context";
import { useMemo, useState } from "react";
import type { LoaderFunctionArgs } from "react-router";
import { redirectDocument, useLoaderData } from "react-router";

import { logoutAndRedirectToLogin } from "~/routes/app/lifecycle/logout.server";

export async function loader({ request }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);
  const { user } = await apiClient.useCase.loadTopLevelInfo({});
  if (!user) {
    // Their session has expired, or their account is gone.
    throw await logoutAndRedirectToLogin(request);
  }
  if (!user.verified) {
    throw redirectDocument("/app/lifecycle/email-verification/verify");
  }

  return {
    user: { name: user.name, email_address: user.email_address },
    expandedRail: readExpandedRail(request.headers.get("Cookie")),
  };
}

/** What is around every page of somebody who is signed in. */
export default function SignedIn() {
  const { user, expandedRail } = useLoaderData<typeof loader>();
  const theme = useTheme();
  const topLevelInfo = useMemo(() => ({ user }), [user]);

  // On a small screen there is one column at a time, with its own top bar and a
  // drawer in place of the rail.
  const phone = !useBigScreen();
  const [showDrawer, setShowDrawer] = useState(false);
  // The wider rail takes room that the columns would otherwise have, so it is
  // only offered where there is a lot of it.
  const roomForExpandedRail = useMediaQuery(theme.breakpoints.up("lg"), {
    defaultMatches: true,
  });
  const [wantsExpandedRail, toggleRailExpanded] = useExpandedRail(expandedRail);
  const railExpanded = wantsExpandedRail && roomForExpandedRail;
  const railWidth = railExpanded ? strataSize.railExpanded : strataSize.rail;

  return (
    <TopLevelInfoContext.Provider value={topLevelInfo}>
      <StrataColumnsShell offsetLeft={phone ? 0 : railWidth} phone={phone}>
        <SmartAppBar compact={phone}>
          <NavigationProgress />
          {phone ? (
            <StrataPhoneLead onOpenDrawer={() => setShowDrawer(true)} />
          ) : (
            <>
              <Box sx={{ width: "9rem", flexShrink: 0, display: "flex" }}>
                <Title />
              </Box>
              <Box sx={{ flex: 1, minWidth: 0, display: "flex", ml: 2 }}>
                <StrataBreadcrumb />
              </Box>
              <StrataColumnMap />
            </>
          )}
        </SmartAppBar>

        {phone ? (
          <StrataDrawer
            open={showDrawer}
            onClose={() => setShowDrawer(false)}
          />
        ) : (
          <StrataRail
            expanded={railExpanded}
            canExpand={roomForExpandedRail}
            onToggleExpanded={toggleRailExpanded}
          />
        )}

        <NestedOutlet />
      </StrataColumnsShell>
    </TopLevelInfoContext.Provider>
  );
}

export const ErrorBoundary = makeRootErrorBoundary({
  error: () => "Something went wrong with this page.",
});
