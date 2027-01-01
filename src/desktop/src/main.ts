// Wiring: starts the desktop app, with its one window, and quits it once that is closed.
import path from "node:path";

import { app } from "electron";

import { openWindow } from "~/open-window";

app.setName(__DESKTOP__.publicName);

if (!app.isPackaged) {
  // Each instance has its own, so that somebody can be signed in on several. The app is otherwise
  // the same to the machine as any other that is made with Electron and not packaged.
  if (process.env.USER_DATA_FOLDER) {
    app.setPath("userData", process.env.USER_DATA_FOLDER);
  }
  app.dock?.setIcon(path.join(import.meta.dirname, "../../assets/icon.png"));
}

app.on("window-all-closed", () => app.quit());

app.once("ready", (_event, launchInfo) => openWindow(launchInfo));
