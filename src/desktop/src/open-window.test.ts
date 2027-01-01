import { beforeEach, describe, expect, it, vi } from "vitest";

import { type LaunchInfo, offerNotifications } from "~/notifications";
import { openWindow } from "~/open-window";

const electron = vi.hoisted(() => ({
  app: { isPackaged: false },
  setPermissionRequestHandler: vi.fn(),
  openExternal: vi.fn(async () => undefined),
  BrowserWindow: vi.fn(),
}));
vi.mock("electron", () => ({
  app: electron.app,
  BrowserWindow: electron.BrowserWindow,
  session: {
    defaultSession: {
      setPermissionRequestHandler: electron.setPermissionRequestHandler,
    },
  },
  shell: { openExternal: electron.openExternal },
}));
vi.mock("~/notifications", () => ({ offerNotifications: vi.fn() }));

const WEB_UI = "https://app.example.com";

type Listener = (...args: unknown[]) => void;

/** Opens the window of the app, with a fake of what Electron makes for it. */
function open(launchInfo?: LaunchInfo) {
  const listeners: Record<string, Listener> = {};
  const window = {
    loadFile: vi.fn(async () => undefined),
    loadURL: vi.fn(async () => undefined),
    show: vi.fn(),
    once: (name: string, listener: Listener) => {
      listeners[name] = listener;
    },
    webContents: {
      getURL: () => `${WEB_UI}/app`,
      on: (name: string, listener: Listener) => {
        listeners[name] = listener;
      },
      setWindowOpenHandler: (handler: Listener) => {
        listeners["open-window"] = handler;
      },
    },
  };
  electron.BrowserWindow.mockImplementation(function () {
    return window;
  });
  openWindow(launchInfo);
  return { window, listeners };
}

function failedWith(window: ReturnType<typeof open>["window"]) {
  const [file, options] = window.loadFile.mock.lastCall as unknown as [
    string,
    { query?: Record<string, string> } | undefined,
  ];
  return file.endsWith("/pages/error.html") ? options?.query : undefined;
}

describe("the window of the desktop app", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.spyOn(console, "error").mockImplementation(() => undefined);
  });

  it("opens with our own page, once that is there to see", () => {
    const { window, listeners } = open();

    expect(electron.BrowserWindow).toHaveBeenCalledWith({
      title: "The Product",
      width: 1200,
      height: 800,
      show: false,
      webPreferences: {},
    });
    expect(window.loadFile).toHaveBeenCalledWith(
      expect.stringMatching(/\/pages\/index\.html$/u),
    );
    expect(window.show).not.toHaveBeenCalled();
    listeners["ready-to-show"]();
    expect(window.show).toHaveBeenCalled();
  });

  it("has notifications only once it is packaged, which is when it is signed", () => {
    open();
    expect(offerNotifications).not.toHaveBeenCalled();

    electron.app.isPackaged = true;
    const launchInfo = { path: "/app/account" };
    const { window } = open(launchInfo);
    electron.app.isPackaged = false;

    expect(electron.BrowserWindow).toHaveBeenLastCalledWith(
      expect.objectContaining({
        webPreferences: {
          preload: expect.stringMatching(/\/preload\/preload\.cjs$/u),
        },
      }),
    );
    expect(offerNotifications).toHaveBeenCalledWith(window, launchInfo);
  });

  it("lets a page copy text, and nothing else that it has to ask for", () => {
    open();
    const [handler] = electron.setPermissionRequestHandler.mock.lastCall!;
    const answer = vi.fn();

    handler(null, "clipboard-sanitized-write", answer);
    expect(answer).toHaveBeenLastCalledWith(true);
    handler(null, "media", answer);
    expect(answer).toHaveBeenLastCalledWith(false);
  });

  it("goes on to other pages of the web UI", () => {
    const { listeners } = open();
    const event = { url: `${WEB_UI}/app/account`, preventDefault: vi.fn() };

    listeners["will-navigate"](event);

    expect(event.preventDefault).not.toHaveBeenCalled();
    expect(electron.openExternal).not.toHaveBeenCalled();
  });

  it("opens other sites in the browser", () => {
    const { listeners } = open();
    const event = { url: "https://example.org/", preventDefault: vi.fn() };

    listeners["will-navigate"](event);

    expect(event.preventDefault).toHaveBeenCalled();
    expect(electron.openExternal).toHaveBeenCalledWith("https://example.org/");
  });

  it("has only the one window, also for a link that asks for another", () => {
    const { window, listeners } = open();

    expect(listeners["open-window"]({ url: `${WEB_UI}/app/account` })).toEqual({
      action: "deny",
    });
    expect(window.loadURL).toHaveBeenCalledWith(`${WEB_UI}/app/account`);

    listeners["open-window"]({ url: "https://example.org/" });
    expect(electron.openExternal).toHaveBeenCalledWith("https://example.org/");

    for (const url of ["file:///etc/passwd", "about:blank", ""]) {
      listeners["open-window"]({ url });
    }
    expect(window.loadURL).toHaveBeenCalledTimes(1);
    expect(electron.openExternal).toHaveBeenCalledTimes(1);
  });

  it("says so when the web UI can't be reached", () => {
    const { window, listeners } = open();
    const fail = (code: number, isMainFrame: boolean) =>
      listeners["did-fail-load"]({}, code, "ERR_FAILED", WEB_UI, isMainFrame);

    fail(-3, true);
    fail(-2, false);
    expect(failedWith(window)).toBeUndefined();

    fail(-2, true);
    expect(failedWith(window)).toEqual({
      reason: "unreachable",
      detail: "ERR_FAILED",
    });
  });

  it("says so when the server has a problem, and not when a page is missing", () => {
    const { window, listeners } = open();

    listeners["did-navigate"]({}, `${WEB_UI}/app/nothing`, 404);
    listeners["did-navigate"]({}, "https://accounts.google.com/", 500);
    listeners["did-navigate"]({}, "file:///app/index.html", -1);
    expect(failedWith(window)).toBeUndefined();

    listeners["did-navigate"]({}, `${WEB_UI}/app`, 502);
    expect(failedWith(window)).toEqual({
      reason: "server-error",
      detail: "502",
    });
  });
});
