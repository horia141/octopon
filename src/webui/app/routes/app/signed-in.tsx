import AccountCircleIcon from "@mui/icons-material/AccountCircleOutlined";
import AdminIcon from "@mui/icons-material/AdminPanelSettingsOutlined";
import AppsIcon from "@mui/icons-material/AppsOutlined";
import OrganisationIcon from "@mui/icons-material/TuneOutlined";
import { Box, useMediaQuery, useTheme } from "@mui/material";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { makeRootErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { NestedOutlet } from "@octopon/core/infra/component/layout/nested-outlet";
import { StrataColumnsShell } from "@octopon/core/infra/component/layout/strata-columns-shell";
import { NavigationProgress } from "@octopon/core/infra/component/navigation-progress";
import {
  type ShellMenu,
  ShellMenuContext,
} from "@octopon/core/infra/component/shell/shell-menu-context";
import { StrataBreadcrumb } from "@octopon/core/infra/component/shell/strata-breadcrumb";
import { StrataColumnMap } from "@octopon/core/infra/component/shell/strata-column-map";
import { StrataDrawer } from "@octopon/core/infra/component/shell/strata-drawer";
import { StrataPhoneLead } from "@octopon/core/infra/component/shell/strata-phone-lead";
import { StrataRail } from "@octopon/core/infra/component/shell/strata-rail";
import { SmartAppBar } from "@octopon/core/infra/component/smart-appbar";
import { strataSize } from "@octopon/core/infra/component/strata-tokens";
import { Title } from "@octopon/core/infra/component/title";
import { useBigScreen } from "@octopon/core/infra/component/use-big-screen";
import { useExpandedRail } from "@octopon/core/infra/component/use-expanded-rail";
import { handleLoaderApiError } from "@octopon/core/infra/errors.server";
import {
  ACCOUNT_PATH,
  ADMIN_PATH,
  organisationAbout,
  organisationHome,
} from "@octopon/core/infra/routes";
import { standardShouldRevalidate } from "@octopon/core/infra/section-filters";
import {
  type OwnOrganisation,
  TopLevelInfoContext,
} from "@octopon/core/infra/top-level-context";
import { PushAddressKeeper } from "@octopon/core/notifications/component/push-address-keeper";
import { DeviceSeenKeeper } from "@octopon/core/users/sub/device/component/device-seen-keeper";
import { loadDeviceCookie } from "@octopon/core/users/sub/device/device-cookie.server";
import { registerDevice } from "@octopon/core/users/sub/device/register-device.server";
import { useCurrentOrganisation } from "@octopon/core/users/sub/organisation/current-organisation";
import { loadLastOrganisation } from "@octopon/core/users/sub/organisation/last-organisation.server";
import { UserRole } from "@octopon/webapi-client";
import { useMemo, useState } from "react";
import type { LoaderFunctionArgs } from "react-router";
import {
  data,
  redirectDocument,
  useLoaderData,
  useLocation,
} from "react-router";

import { SERVICE_PROPERTIES } from "~/logic/config.server";
import { logoutAndRedirect } from "~/routes/app/lifecycle/logout.server";

export async function loader({ request }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);
  const { user } = await apiClient.useCase.loadTopLevelInfo({});
  if (!user) {
    // Their session has expired, or their account is gone.
    throw await logoutAndRedirect(request);
  }
  if (!user.verified) {
    throw redirectDocument("/app/lifecycle/email-verification/verify");
  }

  try {
    const [{ entries }, deviceCookie] = await Promise.all([
      apiClient.useCase.findOrganisations({}),
      registerDevice(
        request,
        apiClient,
        user,
        SERVICE_PROPERTIES.sessionCookieSecure,
      ),
    ]);
    return data(
      {
        user: {
          ref_id: user.ref_id,
          name: user.name,
          email_address: user.email_address,
          timezone: user.timezone,
          role: user.role,
        },
        organisations: entries.map(({ organisation, role }) => ({
          ref_id: organisation.ref_id,
          name: organisation.name,
          role,
        })),
        lastOrganisationId: await loadLastOrganisation(
          request.headers.get("Cookie"),
        ),
        pushMark: (await loadDeviceCookie(request)).pushed,
      },
      deviceCookie ? { headers: { "Set-Cookie": deviceCookie } } : undefined,
    );
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export const shouldRevalidate = standardShouldRevalidate;

/** Where somebody can go from here, and what they can make. */
function shellMenuOf(
  role: UserRole,
  organisation: OwnOrganisation | null,
): ShellMenu {
  return {
    entries:
      organisation === null
        ? []
        : [
            {
              label: "Apps",
              to: organisationHome(organisation.ref_id),
              icon: AppsIcon,
            },
          ],
    ownEntries: [
      { label: "Account", to: ACCOUNT_PATH, icon: AccountCircleIcon },
      ...(organisation === null
        ? []
        : [
            {
              label: "Organisation",
              to: organisationAbout(organisation.ref_id),
              icon: OrganisationIcon,
            },
          ]),
      ...(role === UserRole.ADMIN
        ? [{ label: "Admin", to: ADMIN_PATH, icon: AdminIcon }]
        : []),
    ],
    newEntries: [
      ...(organisation === null
        ? []
        : [
            {
              label: "App",
              to: `${organisationHome(organisation.ref_id)}/new`,
            },
          ]),
      { label: "Organisation", to: "/app/organisations/new" },
    ],
  };
}

/** What is around every page of somebody who is signed in. */
export default function SignedIn() {
  const { user, organisations, lastOrganisationId, pushMark } =
    useLoaderData<typeof loader>();
  const { pathname } = useLocation();
  const theme = useTheme();
  const organisation = useCurrentOrganisation(
    organisations,
    pathname,
    lastOrganisationId,
  );
  const topLevelInfo = useMemo(
    () => ({ user, organisations, organisation }),
    [user, organisations, organisation],
  );
  const shellMenu = useMemo(
    () => shellMenuOf(user.role, organisation),
    [user.role, organisation],
  );

  // On a small screen there is one column at a time, with its own top bar and a
  // drawer in place of the rail.
  const phone = !useBigScreen();
  const [showDrawer, setShowDrawer] = useState(false);
  // The wider rail takes room that the columns would otherwise have, so it is
  // only offered where there is a lot of it.
  const roomForExpandedRail = useMediaQuery(theme.breakpoints.up("lg"), {
    defaultMatches: true,
  });
  const [wantsExpandedRail, toggleRailExpanded] = useExpandedRail();
  const railExpanded = wantsExpandedRail && roomForExpandedRail;
  const railWidth = railExpanded ? strataSize.railExpanded : strataSize.rail;

  return (
    <TopLevelInfoContext.Provider value={topLevelInfo}>
      <ShellMenuContext.Provider value={shellMenu}>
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

          <DeviceSeenKeeper timezone={user.timezone} />
          <PushAddressKeeper userRefId={user.ref_id} lastMark={pushMark} />
          <NestedOutlet />
        </StrataColumnsShell>
      </ShellMenuContext.Provider>
    </TopLevelInfoContext.Provider>
  );
}

export const ErrorBoundary = makeRootErrorBoundary({
  error: () => "Something went wrong with this page.",
});
