import { readFileSync } from "node:fs";
import path from "node:path";
import { parseEnv } from "node:util";

import { shellViteConfig } from "@octopon/shell/vite";
import {
  AppDistribution,
  AppPlatform,
  AppShell,
  Env,
} from "@octopon/webapi-client";
import { defineConfig } from "vite";

const HERE = import.meta.dirname;
const DIST = path.join(HERE, "dist");

// The app takes its config along when it is built, as it has nowhere to read it from later. A
// variable that is set already wins, as `run:desktop` does for the address of the web UI.
const CONFIG = {
  ...parseEnv(readFileSync(path.join(HERE, "../Config.global"), "utf-8")),
  ...parseEnv(readFileSync(path.join(HERE, "Config.project"), "utf-8")),
  ...process.env,
} as Record<string, string>;

const frontDoorUrl = new URL("/frontdoor", CONFIG.HOSTED_GLOBAL_WEBUI_URL);
frontDoorUrl.search = new URLSearchParams({
  clientVersion: CONFIG.VERSION,
  appShell: AppShell.DESKTOP_ELECTRON,
  appPlatform: AppPlatform.DESKTOP_MACOS,
  appDistribution: CONFIG.DISTRIBUTION as AppDistribution,
}).toString();

const DESKTOP: typeof __DESKTOP__ = {
  publicName: CONFIG.PUBLIC_NAME,
  webUiUrl: CONFIG.HOSTED_GLOBAL_WEBUI_URL,
  frontDoorUrl: frontDoorUrl.toString(),
  windowWidth: parseInt(CONFIG.INITIAL_WINDOW_WIDTH, 10),
  windowHeight: parseInt(CONFIG.INITIAL_WINDOW_HEIGHT, 10),
};
const define = { __DESKTOP__: JSON.stringify(DESKTOP) };

// There are three things to build: the pages of the app, with `--mode main` what opens them, which
// runs in Node, and with `--mode preload` what goes between the two.
export default defineConfig(({ mode }) =>
  mode === "main" || mode === "preload"
    ? {
        define,
        resolve: {
          alias: [
            { find: /^~\//, replacement: `${path.join(HERE, "src")}/` },
            { find: /^#\/shell\//, replacement: `${HERE}/../shell/` },
          ],
        },
        build: {
          ssr: path.join(HERE, `src/${mode}.ts`),
          outDir: path.join(DIST, mode),
          emptyOutDir: true,
          rollupOptions: {
            external: ["electron"],
            // The preload runs in the sandbox of the pages, which only takes CommonJS.
            output:
              mode === "preload"
                ? { format: "cjs", entryFileNames: "[name].cjs" }
                : {},
          },
        },
      }
    : shellViteConfig({
        outDir: path.join(DIST, "pages"),
        adapter: path.join(HERE, "src/adapter.ts"),
        // They are opened as files.
        base: "./",
        publicName: CONFIG.PUBLIC_NAME,
        isLocal: CONFIG.ENV === Env.LOCAL,
        define,
      }),
);
