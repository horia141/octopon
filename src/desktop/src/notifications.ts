// The notifications that Apple sends to the app. Only a signed app gets any, and Electron does not
// tell of a click on one by itself.
import {
  type BrowserWindow,
  ipcMain,
  type IpcMainInvokeEvent,
  Notification,
  pushNotifications,
} from "electron";

/** What Electron says that the app was opened with. */
export type LaunchInfo = object;

/**
 * Lets the web UI ask where the app gets its notifications, and what a clicked one opens.
 * `launchInfo` has the one that opened the app, if one did.
 */
export function offerNotifications(
  window: BrowserWindow,
  launchInfo?: LaunchInfo,
): void {
  // What the last clicked one opens, until the web UI takes it.
  let clicked = pathOf(launchInfo);

  const onClick = (path: string) => {
    clicked = path;
    if (window.isMinimized()) {
      window.restore();
    }
    window.show();
    window.webContents.send("notification-clicked");
  };

  ipcMain.handle("push-token", async (event) => {
    onlyForWebUi(event);
    // This is also what has the Mac ask the user if the app may show any.
    await listenForClicks(onClick);
    return await pushNotifications.registerForAPNSNotifications();
  });
  ipcMain.handle("take-clicked-notification", (event) => {
    onlyForWebUi(event);
    const path = clicked;
    clicked = null;
    return path;
  });
  pushNotifications.on(
    "received-apns-notification",
    () => void listenForClicks(onClick),
  );
}

/**
 * Has us told of clicks on what the Mac shows now. Electron only tells of a notification that
 * there is an object for, which for those that Apple sends is only once we ask for them.
 */
async function listenForClicks(onClick: (path: string) => void): Promise<void> {
  shown = await Notification.getHistory();
  for (const notification of shown) {
    // The path that it opens, as the web API puts it there. It is all that there is to see of it.
    notification.on("click", () => onClick(notification.groupId));
  }
}

// They are only good for as long as something holds on to them.
let shown: Notification[] = [];

function pathOf(launchInfo?: LaunchInfo): string | null {
  // It is the whole of what was sent, or has that in it.
  const info = launchInfo as { path?: unknown; userInfo?: unknown } | undefined;
  const sent = (info?.userInfo ?? info) as typeof info;
  return typeof sent?.path === "string" ? sent.path : null;
}

/** Google and Apple open in the window too, for signing in. */
function onlyForWebUi({ senderFrame }: IpcMainInvokeEvent): void {
  if (senderFrame?.origin !== new URL(__DESKTOP__.webUiUrl).origin) {
    throw new Error("Only the web UI may ask for that");
  }
}
