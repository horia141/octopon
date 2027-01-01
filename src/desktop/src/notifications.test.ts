import type { BrowserWindow, IpcMainInvokeEvent } from "electron";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { type LaunchInfo, offerNotifications } from "~/notifications";

const electron = vi.hoisted(() => ({
  handle: vi.fn(),
  getHistory: vi.fn(),
  registerForAPNSNotifications: vi.fn(async () => "0a1b"),
  on: vi.fn(),
}));
vi.mock("electron", () => ({
  ipcMain: { handle: electron.handle },
  Notification: { getHistory: electron.getHistory },
  pushNotifications: {
    registerForAPNSNotifications: electron.registerForAPNSNotifications,
    on: electron.on,
  },
}));

const WEB_UI = "https://app.example.com";

/** One that the Mac shows, which the test can click. */
function shownNotification(groupId: string) {
  let click = () => {};
  return {
    groupId,
    on: (_name: string, listener: () => void) => {
      click = listener;
    },
    click: () => click(),
  };
}

function offer(launchInfo?: LaunchInfo, isMinimized = false) {
  const window = {
    isMinimized: () => isMinimized,
    restore: vi.fn(),
    show: vi.fn(),
    webContents: { send: vi.fn() },
  };
  offerNotifications(window as unknown as BrowserWindow, launchInfo);
  const handlers = Object.fromEntries(electron.handle.mock.calls) as Record<
    string,
    (event: IpcMainInvokeEvent) => unknown
  >;
  const ask = async (channel: string, origin: string | null = WEB_UI) =>
    handlers[channel]({
      senderFrame: origin && { origin },
    } as unknown as IpcMainInvokeEvent);
  const receive = electron.on.mock.lastCall![1] as () => void;
  return { window, ask, receive };
}

beforeEach(() => {
  vi.clearAllMocks();
  electron.getHistory.mockResolvedValue([]);
});

describe("the notifications of the desktop app", () => {
  it("come to an address that the Mac gives", async () => {
    const { ask } = offer();

    expect(await ask("push-token")).toBe("0a1b");
    // It is this that has the Mac ask the user.
    expect(electron.getHistory).toHaveBeenCalled();
  });

  it.each(["https://accounts.google.com", "file://", null])(
    "are not for %s to ask about",
    async (origin) => {
      const { ask } = offer({ path: "/app/account" });

      await expect(ask("push-token", origin)).rejects.toThrow("Only the web");
      await expect(ask("take-clicked-notification", origin)).rejects.toThrow(
        "Only the web",
      );
      expect(electron.registerForAPNSNotifications).not.toHaveBeenCalled();
      expect(await ask("take-clicked-notification")).toBe("/app/account");
    },
  );

  it("open their page with a click, whether from before or new", async () => {
    const [before, later] = [
      shownNotification("/app/account"),
      shownNotification("/app"),
    ];
    electron.getHistory.mockResolvedValue([before]);
    const { window, ask, receive } = offer();
    await ask("push-token");
    expect(await ask("take-clicked-notification")).toBeNull();

    before.click();
    expect(window.show).toHaveBeenCalled();
    expect(window.restore).not.toHaveBeenCalled();
    expect(window.webContents.send).toHaveBeenCalledWith(
      "notification-clicked",
    );
    expect(await ask("take-clicked-notification")).toBe("/app/account");
    expect(await ask("take-clicked-notification")).toBeNull();

    electron.getHistory.mockResolvedValue([later]);
    receive();
    await vi.waitFor(() => {
      later.click();
      expect(window.show).toHaveBeenCalledTimes(2);
    });
    expect(await ask("take-clicked-notification")).toBe("/app");
  });

  it("bring back a window that was put away", async () => {
    const shown = shownNotification("/app");
    electron.getHistory.mockResolvedValue([shown]);
    const { window, ask } = offer(undefined, true);
    await ask("push-token");

    shown.click();

    expect(window.restore).toHaveBeenCalled();
  });

  it.each([
    ["what was sent", { aps: {}, path: "/app/account" }, "/app/account"],
    ["it inside", { userInfo: { path: "/app/account" } }, "/app/account"],
    ["something else", { path: 7 }, null],
    ["nothing", {}, null],
  ])("can open the app, which then has %s", async (_what, info, path) => {
    const { ask } = offer(info);

    expect(await ask("take-clicked-notification")).toBe(path);
  });
});
