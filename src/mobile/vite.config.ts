import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { parseEnv } from "node:util";

import { shellViteConfig } from "@octopon/shell/vite";
import { Env } from "@octopon/webapi-client";

const HERE = import.meta.dirname;

// The app takes its config along when it is built, as it has nowhere to read it from later. A
// variable that is set already wins, as `run:mobile` does for the address of the web UI.
const CONFIG = {
  ...parseEnv(readFileSync(path.join(HERE, "../Config.global"), "utf-8")),
  ...process.env,
} as Record<string, string>;

const MOBILE: typeof __MOBILE__ = {
  clientVersion: CONFIG.VERSION,
  webUiUrl: CONFIG.HOSTED_GLOBAL_WEBUI_URL,
  hasFirebase: existsSync(path.join(HERE, "android/app/google-services.json")),
};

export default shellViteConfig({
  outDir: path.join(HERE, "dist"),
  adapter: path.join(HERE, "src/adapter.ts"),
  // Capacitor serves them as a site.
  base: "/",
  publicName: CONFIG.PUBLIC_NAME,
  isLocal: CONFIG.ENV === Env.LOCAL,
  define: { __MOBILE__: JSON.stringify(MOBILE) },
});
