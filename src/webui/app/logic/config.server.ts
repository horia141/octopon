import {
  loadConfigProjectEnv,
  logServiceStartupBanner,
} from "@octopon/core/config-server";

export interface ServicePropertiesServer {
  webApiServerUrl: string;
}

function loadServicePropertiesOnServer(): ServicePropertiesServer {
  loadConfigProjectEnv(`${process.cwd()}/Config.project`);

  const webApiServerHost = process.env.WEBAPI_SERVER_HOST as string;
  const webApiServerPort = parseInt(
    process.env.WEBAPI_SERVER_PORT as string,
    10,
  );

  return {
    webApiServerUrl: `http://${webApiServerHost}:${webApiServerPort}`,
  };
}

export const SERVICE_PROPERTIES = loadServicePropertiesOnServer();

logServiceStartupBanner("WebUI");
