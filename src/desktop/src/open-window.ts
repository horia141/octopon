import path from "node:path";

import { failureQuery, FailureReason } from "#/shell/lib/failure";
import { app, BrowserWindow, session, shell } from "electron";

import { mayOpenInside, mayOpenOutside } from "~/may-open";
import { type LaunchInfo, offerNotifications } from "~/notifications";

const PAGES_DIR = path.join(import.meta.dirname, "../pages");
const PRELOAD = path.join(import.meta.dirname, "../preload/preload.cjs");

// What Chromium says when something else was opened before a page was there.
const SUPERSEDED = -3;

/**
 * Opens the window of the app, which has our own page until the web UI is there. `launchInfo` is
 * what Electron says that the app was opened with.
 */
export function openWindow(launchInfo?: LaunchInfo): BrowserWindow {
  // Apple sends nothing to an app that is not signed, and ours is once it is packaged. What comes
  // with the preload is also how our own page knows to tell the web UI of it.
  const hasNotifications = app.isPackaged;
  const window = new BrowserWindow({
    title: __DESKTOP__.publicName,
    width: __DESKTOP__.windowWidth,
    height: __DESKTOP__.windowHeight,
    // Until there is something to see.
    show: false,
    webPreferences: hasNotifications ? { preload: PRELOAD } : {},
  });
  window.once("ready-to-show", () => window.show());
  refusePermissions();
  keepInside(window);
  showFailures(window);
  if (hasNotifications) {
    offerNotifications(window, launchInfo);
  }
  void window.loadFile(path.join(PAGES_DIR, "index.html"));
  return window;
}

/** Electron grants a page all that it asks for, such as the camera. Ours only copies text. */
function refusePermissions(): void {
  session.defaultSession.setPermissionRequestHandler(
    (_contents, permission, answer) =>
      answer(permission === "clipboard-sanitized-write"),
  );
}

/** Opens in the browser what is not the web UI. */
function keepInside(window: BrowserWindow): void {
  const openOutside = (url: string) => {
    if (mayOpenOutside(url)) {
      void shell.openExternal(url);
    }
  };
  const isInside = (url: string) =>
    URL.canParse(url) &&
    mayOpenInside(url, window.webContents.getURL(), __DESKTOP__.webUiUrl);

  window.webContents.on("will-navigate", (event) => {
    if (!isInside(event.url)) {
      event.preventDefault();
      openOutside(event.url);
    }
  });
  // There is one window, so a link that asks for another gets this one.
  window.webContents.setWindowOpenHandler(({ url }) => {
    if (isInside(url)) {
      void window.loadURL(url);
    } else {
      openOutside(url);
    }
    return { action: "deny" };
  });
}

/** Shows our own page when the web UI can't be opened, or says that it has a problem. */
function showFailures(window: BrowserWindow): void {
  const showFailure = (reason: FailureReason, detail: string | number) => {
    console.error("The web UI could not be opened:", reason, detail);
    void window.loadFile(path.join(PAGES_DIR, "error.html"), {
      query: failureQuery(reason, detail),
    });
  };

  window.webContents.on(
    "did-fail-load",
    (_event, code, error, _url, isMainFrame) => {
      if (isMainFrame && code !== SUPERSEDED) {
        showFailure(FailureReason.UNREACHABLE, error);
      }
    },
  );
  window.webContents.on("did-navigate", (_event, url, status) => {
    if (
      status >= 500 &&
      new URL(url).origin === new URL(__DESKTOP__.webUiUrl).origin
    ) {
      showFailure(FailureReason.SERVER_ERROR, status);
    }
  });
}
