import plexMono400Css from "@fontsource/ibm-plex-mono/400.css?url";
import plexMono500Css from "@fontsource/ibm-plex-mono/500.css?url";
import plexSans400ItalicCss from "@fontsource/ibm-plex-sans/400-italic.css?url";
import plexSans400Css from "@fontsource/ibm-plex-sans/400.css?url";
import plexSans500Css from "@fontsource/ibm-plex-sans/500.css?url";
import plexSans600Css from "@fontsource/ibm-plex-sans/600.css?url";
import plexSerif400Css from "@fontsource/ibm-plex-serif/400.css?url";
import plexSerif500Css from "@fontsource/ibm-plex-serif/500.css?url";
import { CssBaseline, ThemeProvider } from "@mui/material";
import {
  GlobalPropertiesContext,
  serverToClientGlobalProperties,
} from "@octopon/core/config-client";
import { GLOBAL_PROPERTIES } from "@octopon/core/config-server";
import { loadFrontDoorInfo } from "@octopon/core/frontdoor.server";
import { getGuestApiClient } from "@octopon/core/infra/api-clients.server";
import { ApplyColorSchemeScript } from "@octopon/core/infra/component/apply-color-scheme-script";
import { makeRootErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { StrataColorVariables } from "@octopon/core/infra/component/strata-color-variables";
import {
  buildStrataTheme,
  STRATA_APP_BACKGROUND,
} from "@octopon/core/infra/component/strata-theme";
import { useColorScheme } from "@octopon/core/infra/component/use-color-scheme";
import { FrontDoorInfoContext } from "@octopon/core/infra/frontdoor-info-context";
import { readOsColorScheme } from "@octopon/core/infra/os-color-scheme";
import { refuseCrossSiteActions } from "@octopon/core/infra/refuse-cross-site-actions";
import { isAppPath, isSignedInPath } from "@octopon/core/infra/routes";
import { NotificationOpener } from "@octopon/core/notifications/component/notification-opener";
import { ensureDeviceCookie } from "@octopon/core/users/sub/device/device-cookie.server";
import { ColorScheme } from "@octopon/webapi-client";
import { SnackbarProvider } from "notistack";
import { StrictMode, useContext, useEffect, type ReactNode } from "react";
import type {
  LoaderFunctionArgs,
  MiddlewareFunction,
  ShouldRevalidateFunction,
} from "react-router";
import {
  data,
  Links,
  Meta,
  Outlet,
  Scripts,
  ScrollRestoration,
  useRouteLoaderData,
} from "react-router";

import {
  serverToClientServiceProperties,
  ServicePropertiesContext,
} from "~/logic/config";
import { SERVICE_PROPERTIES } from "~/logic/config.server";

const THEMES = {
  dark: buildStrataTheme("dark"),
  light: buildStrataTheme("light"),
};

export const middleware: MiddlewareFunction<Response>[] = [
  refuseCrossSiteActions,
];

export async function loader({ request, url }: LoaderFunctionArgs) {
  let colorScheme: ColorScheme = ColorScheme.SYSTEM;
  let useExpandedRail = false;

  if (isSignedInPath(url.pathname)) {
    try {
      const apiClient = await getGuestApiClient(request);
      const { web_ui_settings } = await apiClient.useCase.loadWebUiSettings({});
      colorScheme = web_ui_settings.color_scheme;
      useExpandedRail = web_ui_settings.use_expanded_rail;
    } catch {
      // Nobody is signed in. What the page itself loads says where that leads.
    }
  }

  // Also before anybody signs in, so that there is an id to register the device by
  // the first time that they are.
  const deviceCookie = isAppPath(url.pathname)
    ? await ensureDeviceCookie(request, SERVICE_PROPERTIES.sessionCookieSecure)
    : null;

  return data(
    {
      globalProperties: serverToClientGlobalProperties(GLOBAL_PROPERTIES),
      serviceProperties: serverToClientServiceProperties(SERVICE_PROPERTIES),
      frontDoor: await loadFrontDoorInfo(GLOBAL_PROPERTIES.version, request),
      colorScheme,
      osColorScheme: readOsColorScheme(request.headers.get("Cookie")),
      useExpandedRail,
    },
    deviceCookie ? { headers: { "Set-Cookie": deviceCookie } } : undefined,
  );
}

/** The settings of the user are only here on the pages for who is signed in. */
export const shouldRevalidate: ShouldRevalidateFunction = (args) =>
  isSignedInPath(args.currentUrl.pathname) !==
    isSignedInPath(args.nextUrl.pathname) || args.defaultShouldRevalidate;

export function meta(props: {
  loaderData?: Awaited<ReturnType<typeof loader>>["data"];
}) {
  return [{ title: props.loaderData?.globalProperties.publicName }];
}

export function links() {
  return [
    { rel: "stylesheet", href: plexSans400Css },
    { rel: "stylesheet", href: plexSans400ItalicCss },
    { rel: "stylesheet", href: plexSans500Css },
    { rel: "stylesheet", href: plexSans600Css },
    { rel: "stylesheet", href: plexMono400Css },
    { rel: "stylesheet", href: plexMono500Css },
    { rel: "stylesheet", href: plexSerif400Css },
    { rel: "stylesheet", href: plexSerif500Css },
    // There is no icon yet, and without this a browser asks for one.
    { rel: "icon", href: "data:," },
  ];
}

/** The document around every page, and around what shows when one fails. */
export function Layout(props: { children: ReactNode }) {
  // There is none when what failed is this loader, or when no page is at the
  // address: then the contexts say what they do by default.
  const loaderData = useRouteLoaderData<typeof loader>("root");
  const defaultGlobalProperties = useContext(GlobalPropertiesContext);
  const defaultServiceProperties = useContext(ServicePropertiesContext);
  const defaultFrontDoor = useContext(FrontDoorInfoContext);
  const colorScheme = loaderData?.colorScheme ?? ColorScheme.SYSTEM;
  const scheme = useColorScheme(colorScheme, loaderData?.osColorScheme ?? null);

  // Effects only run once hydration has committed, so this tells the browser
  // tests when clicks and fills stop getting lost to it.
  useEffect(() => {
    document.documentElement.dataset.hydrated = "true";
  }, []);

  return (
    <html
      lang="en"
      suppressHydrationWarning
      data-color-scheme={scheme}
      style={{ backgroundColor: STRATA_APP_BACKGROUND }}
    >
      <head>
        <meta charSet="utf-8" />
        {/* MUI's styled engine inserts this into <head> on load if it's
            missing, which happens before hydration and makes it fail. Render it
            ourselves so the server and client markup match. */}
        <meta name="emotion-insertion-point" content="" />
        {/* An iPhone zooms in on a field with small text when it is tapped, and
            stays there, unless the page can't be zoomed. Safari still lets
            people zoom in themselves. */}
        <meta
          name="viewport"
          content="width=device-width, initial-scale=1, viewport-fit=cover, user-scalable=no"
        />
        <StrataColorVariables />
        <ApplyColorSchemeScript
          followDevice={colorScheme === ColorScheme.SYSTEM}
        />
        <Meta />
        <Links />
      </head>
      <body>
        <StrictMode>
          <GlobalPropertiesContext.Provider
            value={loaderData?.globalProperties ?? defaultGlobalProperties}
          >
            <ServicePropertiesContext.Provider
              value={loaderData?.serviceProperties ?? defaultServiceProperties}
            >
              <FrontDoorInfoContext.Provider
                value={loaderData?.frontDoor ?? defaultFrontDoor}
              >
                <ThemeProvider theme={THEMES[scheme]}>
                  <SnackbarProvider>
                    <CssBaseline enableColorScheme />
                    {props.children}
                  </SnackbarProvider>
                </ThemeProvider>
              </FrontDoorInfoContext.Provider>
            </ServicePropertiesContext.Provider>
          </GlobalPropertiesContext.Provider>
        </StrictMode>
        <ScrollRestoration />
        <Scripts />
      </body>
    </html>
  );
}

export default function Root() {
  return (
    <>
      <NotificationOpener />
      <Outlet />
    </>
  );
}

export const ErrorBoundary = makeRootErrorBoundary({
  notFound: () => "There is nothing at this address.",
  error: () => "Something went wrong with this page.",
});
