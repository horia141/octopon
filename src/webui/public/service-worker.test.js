// @vitest-environment node
import { beforeEach, describe, expect, it, vi } from "vitest";

const ORIGIN = "https://app.example.com";
const APPS = "/app/organisations/12/apps";

// What the browser gives a service worker, as much of it as ours uses.
const handlers = {};
const worker = {
  location: { origin: ORIGIN },
  addEventListener: (name, handler) => {
    handlers[name] = handler;
  },
  skipWaiting: vi.fn(),
  registration: { showNotification: vi.fn(async () => {}) },
  clients: { matchAll: vi.fn(), openWindow: vi.fn(async () => {}) },
};
vi.stubGlobal("self", worker);
await import("./service-worker.js");

async function send(name, event) {
  let done;
  handlers[name]({ ...event, waitUntil: (promise) => (done = promise) });
  await done;
}

beforeEach(() => {
  vi.clearAllMocks();
  worker.clients.matchAll.mockResolvedValue([]);
});

describe("the service worker", () => {
  it("handles a push and a click, and no fetch", () => {
    expect(Object.keys(handlers).sort()).toEqual([
      "install",
      "notificationclick",
      "push",
    ]);
  });

  it("takes over from an older one at once", async () => {
    await send("install", {});

    expect(worker.skipWaiting).toHaveBeenCalled();
  });

  it("shows what a push says", async () => {
    const said = { title: "It is done", text: "Look at it", path: APPS };
    await send("push", { data: { json: () => said } });

    expect(worker.registration.showNotification).toHaveBeenCalledWith(
      "It is done",
      { body: "Look at it", data: { path: APPS } },
    );
  });

  it.each([
    ["nothing", null, "Open ThoughtForge to see what is new."],
    [
      "something else",
      {
        json: () => {
          throw new SyntaxError("not JSON");
        },
      },
      "Open ThoughtForge to see what is new.",
    ],
    ["too little", { json: () => ({}) }, ""],
  ])("still shows a notification for a push of %s", async (_of, data, body) => {
    await send("push", { data });

    expect(worker.registration.showNotification).toHaveBeenCalledWith(
      "ThoughtForge",
      expect.objectContaining({ body }),
    );
  });
});

describe("a click on a notification", () => {
  async function click(data) {
    const close = vi.fn();
    await send("notificationclick", { notification: { close, data } });
    expect(close).toHaveBeenCalled();
  }

  it("opens the page it leads to, with no tab open", async () => {
    await click({ path: APPS });

    expect(worker.clients.openWindow).toHaveBeenCalledWith(ORIGIN + APPS);
  });

  it("goes there in the tab last used, one from before the worker too", async () => {
    const said = [];
    const aTab = (name) => ({
      focus: async () => said.push(`focus ${name}`),
      postMessage: (message) => said.push([name, message]),
    });
    worker.clients.matchAll.mockResolvedValue([aTab("last"), aTab("other")]);

    await click({ path: `${APPS}?from=push` });

    expect(said).toEqual([
      "focus last",
      ["last", { type: "open-page", path: `${APPS}?from=push` }],
    ]);
    expect(worker.clients.openWindow).not.toHaveBeenCalled();
    expect(worker.clients.matchAll).toHaveBeenCalledWith({
      type: "window",
      includeUncontrolled: true,
    });
  });

  it.each([
    ["another site", { path: "https://evil.example/app" }],
    ["another site, with no scheme", { path: "//evil.example/app" }],
    ["what is no address", { path: "https://" }],
    ["nowhere", { path: undefined }],
    ["nothing at all", undefined],
  ])("goes home rather than to %s", async (_where, data) => {
    await click(data);

    expect(worker.clients.openWindow).toHaveBeenCalledWith(`${ORIGIN}/app`);
  });
});
