import { existsSync } from "node:fs";

import type {
  Env,
  Instance,
  OctoponAgentBackend,
  OctoponAuthProvider,
  OctoponNotificationsBackend,
  Universe,
} from "@octopon/webapi-client";
import { config } from "dotenv";

/** What is the same for every program, as in `OctoponGlobalProperties` of the Python code. */
export interface GlobalPropertiesServer {
  publicName: string;
  description: string;
  universe: Universe;
  env: Env;
  instance: Instance;
  version: string;
  authProvider: OctoponAuthProvider;
  notificationsBackend: OctoponNotificationsBackend;
  agentBackend: OctoponAgentBackend;
  /** Where Apple sends people back to, and Google too unless the web UI is a local one. */
  hostedGlobalWebUiUrl: string;
}

function loadGlobalPropertiesOnServer(): GlobalPropertiesServer {
  // Every site is a folder of `src`, and runs from there.
  config({ path: `${process.cwd()}/../Config.global`, quiet: true });

  return {
    publicName: process.env.PUBLIC_NAME as string,
    description: process.env.DESCRIPTION as string,
    universe: process.env.UNIVERSE as Universe,
    env: process.env.ENV as Env,
    instance: process.env.INSTANCE as Instance,
    version: process.env.VERSION as string,
    authProvider: process.env.AUTH_PROVIDER as OctoponAuthProvider,
    notificationsBackend: process.env
      .NOTIFICATIONS as OctoponNotificationsBackend,
    agentBackend: process.env.AGENT as OctoponAgentBackend,
    hostedGlobalWebUiUrl: process.env.HOSTED_GLOBAL_WEBUI_URL as string,
  };
}

export const GLOBAL_PROPERTIES = loadGlobalPropertiesOnServer();

/** Load Config.project and optional Config.project.secret from the same directory. */
export function loadConfigProjectEnv(configProjectPath: string): void {
  config({ path: configProjectPath, quiet: true });
  const secretsPath = `${configProjectPath}.secret`;
  if (existsSync(secretsPath)) {
    config({ path: secretsPath, override: true, quiet: true });
  }
}

/** What each site says when it starts, as the Python programs do. */
export function logServiceStartupBanner(serviceName: string): void {
  console.log("=".repeat(80));
  console.log(`Starting ${GLOBAL_PROPERTIES.publicName} ${serviceName}:`);
  console.log(`  Version: ${GLOBAL_PROPERTIES.version}`);
  console.log(`  Universe: ${GLOBAL_PROPERTIES.universe}`);
  console.log(`  Environment: ${GLOBAL_PROPERTIES.env}`);
  console.log(`  Instance: ${GLOBAL_PROPERTIES.instance}`);
  console.log("=".repeat(80));
}
