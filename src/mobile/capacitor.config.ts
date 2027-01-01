import { readFileSync } from "node:fs";
import { parseEnv } from "node:util";

import type { CapacitorConfig } from "@capacitor/cli";
import { KeyboardResize } from "@capacitor/keyboard";

// Capacitor turns this into CommonJS and runs it in this folder, so the path is from here.
const CONFIG = {
  ...parseEnv(readFileSync("../Config.global", "utf-8")),
  ...process.env,
} as Record<string, string>;

const config: CapacitorConfig = {
  appId: CONFIG.BUNDLE_ID,
  appName: CONFIG.PUBLIC_NAME,
  webDir: "dist",
  server: {
    cleartext: CONFIG.ENV === "local",
    // Only the web UI opens inside of the app, next to its own pages. Capacitor gives the rest to
    // the phone, as far as `ShellViewController.swift` and `MainActivity.java` let it.
    allowNavigation: [new URL(CONFIG.HOSTED_GLOBAL_WEBUI_URL).hostname],
    errorPath: "error.html",
  },
  ios: {
    allowsLinkPreview: false,
  },
  plugins: {
    SplashScreen: {
      // The first page does that, once it is there.
      launchAutoHide: false,
    },
    Keyboard: {
      resize: KeyboardResize.Body,
    },
  },
};

export default config;
