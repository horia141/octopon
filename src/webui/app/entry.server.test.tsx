// @vitest-environment node
import type { PassThrough } from "node:stream";

import { registerApiClients } from "@octopon/core/infra/api-clients.server";
import { AUTH_TOKEN_NAME } from "@octopon/core/infra/names";
import { renderToPipeableStream } from "react-dom/server";
import type { EntryContext } from "react-router";
import { afterEach, describe, expect, it, vi } from "vitest";

import handleRequest, { streamTimeout } from "~/entry.server";
import { commitSession, getSession } from "~/sessions";

vi.mock("react-dom/server", () => ({ renderToPipeableStream: vi.fn() }));
vi.mock("@octopon/core/infra/api-clients.server", () => ({
  registerApiClients: vi.fn(),
}));
vi.mock("@octopon/core/config-server", () => ({
  GLOBAL_PROPERTIES: {
    universe: "u",
    env: "local",
    instance: "i",
    version: "1.2.3",
  },
}));
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: {
    webApiServerUrl: "http://webapi:8104",
    sessionCookieSecure: true,
    sessionCookieSecret: "test-secret",
  },
}));

// Before the setup resets the fakes after the first test.
const registered = [...vi.mocked(registerApiClients).mock.calls];

interface RenderOptions {
  onShellReady(): void;
  onShellError(error: unknown): void;
  onError(error: unknown): void;
}

/** Renders as React would: it has the options it was given, and pipes a body. */
function rendering(then: (options: RenderOptions) => void) {
  const abort = vi.fn();
  vi.mocked(renderToPipeableStream).mockImplementation((_element, options) => {
    queueMicrotask(() => then(options as RenderOptions));
    return {
      pipe: ((body: PassThrough) => body.end("<html></html>")) as never,
      abort,
    };
  });
  return abort;
}

function ask() {
  return handleRequest(
    new Request("http://site/"),
    200,
    new Headers(),
    {} as EntryContext,
  );
}

describe("the server's entry to the web UI", () => {
  afterEach(() => {
    vi.useRealTimers();
  });

  it("says where the web API is, who is signed in, and where to do that", async () => {
    const [[adapter]] = registered;
    const session = await getSession(null);
    session.set(AUTH_TOKEN_NAME, "t");
    const cookie = (await commitSession(session)).split(";")[0];

    expect(adapter.webApiServerUrl).toBe("http://webapi:8104");
    expect(adapter.loginPath).toBe("/app/lifecycle/login/local/login");
    expect(
      await adapter.getAuthToken(
        new Request("http://site/", { headers: { Cookie: cookie } }),
      ),
    ).toBe("t");
    expect(
      await adapter.getAuthToken(new Request("http://site/")),
    ).toBeUndefined();
  });

  it("gives a page in UTF-8, and says which instance it is from", async () => {
    rendering((options) => options.onShellReady());

    const response = await ask();

    expect(response.status).toBe(200);
    expect(Object.fromEntries(response.headers)).toEqual({
      "content-type": "text/html; charset=utf-8",
      "x-frame-options": "DENY",
      "x-octopon-universe": "u",
      "x-octopon-env": "local",
      "x-octopon-instance": "i",
      "x-octopon-version": "1.2.3",
    });
    expect(await response.text()).toBe("<html></html>");
  });

  it("gives a 500 when a part of it failed", async () => {
    const said = vi.spyOn(console, "error").mockImplementation(() => undefined);
    const failure = new Error("boom");
    rendering((options) => {
      options.onError(failure);
      options.onShellReady();
    });

    expect((await ask()).status).toBe(500);
    expect(said).toHaveBeenCalledWith(failure);
  });

  it("fails when there is not even a part of it", async () => {
    const failure = new Error("boom");
    rendering((options) => options.onShellError(failure));

    await expect(ask()).rejects.toBe(failure);
  });

  it("gives up on one that takes too long, and on no other", async () => {
    vi.useFakeTimers();

    const slow = rendering(() => undefined);
    void ask();
    await vi.advanceTimersByTimeAsync(streamTimeout + 1000);
    expect(slow).toHaveBeenCalled();

    const quick = rendering((options) => options.onShellReady());
    await (await ask()).text();
    await vi.advanceTimersByTimeAsync(streamTimeout + 1000);
    expect(quick).not.toHaveBeenCalled();
  });
});
