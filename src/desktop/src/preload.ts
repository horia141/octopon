// Wiring: gives the pages in the window what they may ask of the Mac. `notifications.ts` answers
// only the web UI.
import type { DesktopBridge } from "@octopon/core/desktop-bridge";
import { contextBridge, ipcRenderer } from "electron";

const bridge: DesktopBridge = {
  pushToken: () => ipcRenderer.invoke("push-token"),
  onNotificationClick: (listener) => {
    // What was clicked is asked for, so that one from before the page was there is not lost.
    const take = async () => {
      const path = await ipcRenderer.invoke("take-clicked-notification");
      if (path !== null) {
        listener(path);
      }
    };
    ipcRenderer.on("notification-clicked", take);
    void take();
    return () => ipcRenderer.removeListener("notification-clicked", take);
  },
};

contextBridge.exposeInMainWorld("octoponDesktop", bridge);
