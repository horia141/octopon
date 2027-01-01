import {
  GLOBAL_PROPERTIES,
  loadConfigProjectEnv,
  logServiceStartupBanner,
} from "@octopon/core/config-server";
import { Env } from "@octopon/webapi-client";

import type { NativeSignInConfig } from "~/logic/config";

export interface ServicePropertiesServer {
  webApiServerUrl: string;
  /** Where people reach this site, for the links that they send each other. */
  webUiUrl: string;
  sessionCookieSecure: boolean;
  sessionCookieSecret: string;
  nativeSignIn: NativeSignInConfig;
}

function loadServicePropertiesOnServer(): ServicePropertiesServer {
  loadConfigProjectEnv(`${process.cwd()}/Config.project`);

  const webApiServerHost = process.env.WEBAPI_SERVER_HOST as string;
  const webApiServerPort = parseInt(
    process.env.WEBAPI_SERVER_PORT as string,
    10,
  );

  const sessionCookieSecret = process.env.SESSION_COOKIE_SECRET as string;
  // Whoever knows it can make a session of their own.
  if (
    GLOBAL_PROPERTIES.env !== Env.LOCAL &&
    ["", "FAKEFAKE"].includes(sessionCookieSecret)
  ) {
    throw new Error(
      `A real SESSION_COOKIE_SECRET is required when ENV=${GLOBAL_PROPERTIES.env}`,
    );
  }

  return {
    webApiServerUrl: `http://${webApiServerHost}:${webApiServerPort}`,
    webUiUrl: (process.env.WEBUI_URL as string).replace(/\/+$/, ""),
    sessionCookieSecure: process.env.SESSION_COOKIE_SECURE === "true",
    sessionCookieSecret,
    nativeSignIn: {
      googleWebClientId: process.env.GOOGLE_CLIENT_ID as string,
      googleIosClientId: process.env.GOOGLE_IOS_CLIENT_ID as string,
    },
  };
}

export const SERVICE_PROPERTIES = loadServicePropertiesOnServer();

logServiceStartupBanner("WebUI");
