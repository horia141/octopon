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

/** The clients of a site, for which somebody with a token is signed in. */
async function registered(token?: string) {
  const clients = await fresh();
  clients.registerApiClients({
    webApiServerUrl: "http://webapi",
    getAuthToken: async () => token,
    loginPath: "/login",
  });
  return clients;
}

function stubFetch() {
  const fetched = vi.fn(async (_url: string, _init: RequestInit) =>
    Response.json({ database_works: true }),
  );
  vi.stubGlobal("fetch", fetched);
  return {
    urls: () => fetched.mock.calls.map(([url]) => url),
    headers: () =>
      fetched.mock.calls.map(([, init]) => new Headers(init.headers)),
  };
}

describe("the API clients", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("need the site to say where the web API is first", async () => {
    const { getGuestApiClient } = await fresh();

    await expect(getGuestApiClient(request("Ada's"))).rejects.toThrow(
      "registerApiClients",
    );
  });

  it("call it there, and say how somebody came and which trace it is", async () => {
    const fetched = stubFetch();
    const { getGuestApiClient } = await registered();

    await (await getGuestApiClient(request("iPhone"))).health.healthCheck({});
    await (await getGuestApiClient(request("X11"))).health.healthCheck({});

    expect(fetched.urls()).toEqual([
      "http://webapi/health-check",
      "http://webapi/health-check",
    ]);
    const [first, second] = fetched.headers();
    expect(first.get(FRONTDOOR_HEADER)).toBe("1.2.3:browser:mobile-ios:web");
    expect(second.get(FRONTDOOR_HEADER)).toBe(
      "1.2.3:browser:desktop-linux:web",
    );
    expect(first.get(TRACE_ID_HEADER)).not.toBe(second.get(TRACE_ID_HEADER));
    expect(first.get("Authorization")).toBeNull();
  });

  it("say who is signed in, to what is for anybody too", async () => {
    const fetched = stubFetch();
    const { getGuestApiClient, getLoggedInApiClient } = await registered("t");

    await (await getGuestApiClient(request("X11"))).health.healthCheck({});
    await (await getLoggedInApiClient(request("X11"))).health.healthCheck({});

    expect(fetched.headers().map((it) => it.get("Authorization"))).toEqual([
      "Bearer t",
      "Bearer t",
    ]);
  });

  it("can be for somebody who got a token just now", async () => {
    const fetched = stubFetch();
    const { getApiClientWithToken } = await registered();

    await (
      await getApiClientWithToken(request("X11"), "new")
    ).health.healthCheck({});

    expect(fetched.headers()[0].get("Authorization")).toBe("Bearer new");
  });

  it("send whoever is not signed in to do so first, where that is needed", async () => {
    const { getLoggedInApiClient } = await registered();

    const thrown = await getLoggedInApiClient(request("X11")).catch(
      (error: Response) => error,
    );

    expect((thrown as Response).headers.get("Location")).toBe("/login");
  });
});
