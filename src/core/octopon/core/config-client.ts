import {
  Env,
  type Instance,
  OctoponAuthProvider,
  OctoponNotificationsBackend,
  type Universe,
} from "@octopon/webapi-client";
import { createContext } from "react";

import type { GlobalPropertiesServer } from "#/core/config-server";

/** What is the same for every program, as far as a browser may know it. */
export interface GlobalPropertiesClient {
  publicName: string;
  description: string;
  universe: Universe;
  env: Env;
  instance: Instance;
  version: string;
  authProvider: OctoponAuthProvider;
  notificationsBackend: OctoponNotificationsBackend;
}

export const GlobalPropertiesContext = createContext<GlobalPropertiesClient>({
  publicName: "FAKE-FAKE",
  description: "FAKE-FAKE",
  universe: "dev",
  env: Env.LOCAL,
  instance: "dev",
  version: "FAKE-FAKE",
  authProvider: OctoponAuthProvider.LOCAL,
  notificationsBackend: OctoponNotificationsBackend.NOOP,
});

// Names each one, so that what is added for the server is not sent to browsers.
export function serverToClientGlobalProperties(
  globalPropertiesServer: GlobalPropertiesServer,
): GlobalPropertiesClient {
  return {
    publicName: globalPropertiesServer.publicName,
    description: globalPropertiesServer.description,
    universe: globalPropertiesServer.universe,
    env: globalPropertiesServer.env,
    instance: globalPropertiesServer.instance,
    version: globalPropertiesServer.version,
    authProvider: globalPropertiesServer.authProvider,
    notificationsBackend: globalPropertiesServer.notificationsBackend,
  };
}
