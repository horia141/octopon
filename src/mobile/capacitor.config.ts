import { readFileSync } from "node:fs";
import { parseEnv } from "node:util";

import type { CapacitorConfig } from "@capacitor/cli";
import { KeyboardResize } from "@capacitor/keyboard";

// Capacitor turns this into CommonJS and runs it in this folder, so the path is from here.
const CONFIG = {
  ...parseEnv(readFileSync("../Config.global", "utf-8")),
  ...process.env,
} as Record<string, string>;

const WEB_UI = new URL(CONFIG.HOSTED_GLOBAL_WEBUI_URL);

const config: CapacitorConfig = {
  appId: CONFIG.BUNDLE_ID,
  appName: CONFIG.PUBLIC_NAME,
  webDir: "dist",
  server: {
    cleartext: CONFIG.ENV === "local",
    // Only the web UI opens inside of the app, next to its own pages. Capacitor gives the rest to
    // the phone, as far as `ShellViewController.swift` and `MainActivity.java` let it. The first is
    // what it knows a page by, and the second is what may use the plugins on Android, which is
    // otherwise only a page over https.
    allowNavigation: [WEB_UI.hostname, WEB_UI.origin],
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
    PushNotifications: {
      // An iPhone shows nothing while the app is open, unless it is told to.
      presentationOptions: ["banner", "list", "sound"],
    },
    SocialLogin: {
      // What is left out is not built into the app.
      providers: { google: true, apple: true, facebook: false, twitter: false },
    },
  },
};

export default config;
