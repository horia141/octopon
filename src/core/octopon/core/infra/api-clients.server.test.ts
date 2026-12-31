// @vitest-environment node
import { afterEach, describe, expect, it, vi } from "vitest";

import { FRONTDOOR_HEADER, TRACE_ID_HEADER } from "#/core/infra/names";

vi.mock("#/core/config-server", () => ({
  GLOBAL_PROPERTIES: { version: "1.2.3" },
}));

async function fresh() {
  vi.resetModules();
  return await import("#/core/infra/api-clients.server");
}

function request(userAgent: string): Request {
  return new Request("http://site/", { headers: { "User-Agent": userAgent } });
}

describe("the API clients", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("need the site to say where the web API is first", async () => {
    const { getGuestApiClient } = await fresh();

    expect(() => getGuestApiClient(request("Ada's"))).toThrow(
      "registerApiClients",
    );
  });

  it("call it there, and say how somebody came and which trace it is", async () => {
    const fetched = vi.fn(async (_url: string, _init: RequestInit) =>
      Response.json({ database_works: true }),
    );
    vi.stubGlobal("fetch", fetched);
    const { getGuestApiClient, registerApiClients } = await fresh();
    registerApiClients({ webApiServerUrl: "http://webapi" });

    await getGuestApiClient(request("iPhone")).health.healthCheck({});
    await getGuestApiClient(request("X11")).health.healthCheck({});

    expect(fetched.mock.calls.map(([url]) => url)).toEqual([
      "http://webapi/health-check",
      "http://webapi/health-check",
    ]);
    const [first, second] = fetched.mock.calls.map(
      ([, init]) => new Headers(init.headers),
    );
    expect(first.get(FRONTDOOR_HEADER)).toBe("1.2.3:browser:mobile-ios:web");
    expect(second.get(FRONTDOOR_HEADER)).toBe(
      "1.2.3:browser:desktop-macos:web",
    );
    expect(first.get(TRACE_ID_HEADER)).not.toBe(second.get(TRACE_ID_HEADER));
  });
});
