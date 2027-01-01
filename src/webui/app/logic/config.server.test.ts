// @vitest-environment node
import { Env } from "@octopon/webapi-client";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("@octopon/core/config-server", () => ({
  GLOBAL_PROPERTIES: { env: "local" },
  loadConfigProjectEnv: vi.fn(),
  logServiceStartupBanner: vi.fn(),
}));

async function read(env: Env, secret: string) {
  vi.resetModules();
  const { GLOBAL_PROPERTIES } = await import("@octopon/core/config-server");
  GLOBAL_PROPERTIES.env = env;
  vi.stubEnv("SESSION_COOKIE_SECRET", secret);
  return (await import("~/logic/config.server")).SERVICE_PROPERTIES;
}

describe("the config of the web UI", () => {
  beforeEach(() => {
    vi.stubEnv("WEBAPI_SERVER_HOST", "webapi");
    vi.stubEnv("WEBAPI_SERVER_PORT", "8104");
    vi.stubEnv("WEBUI_URL", "https://app.example.com/");
    vi.stubEnv("SESSION_COOKIE_SECURE", "false");
    vi.stubEnv("GOOGLE_CLIENT_ID", "web");
    vi.stubEnv("GOOGLE_IOS_CLIENT_ID", "ios");
  });

  afterEach(() => {
    vi.unstubAllEnvs();
  });

  it("is read from its own file and the environment, and said", async () => {
    expect(await read(Env.LOCAL, "FAKEFAKE")).toEqual({
      webApiServerUrl: "http://webapi:8104",
      webUiUrl: "https://app.example.com",
      sessionCookieSecure: false,
      sessionCookieSecret: "FAKEFAKE",
      nativeSignIn: { googleWebClientId: "web", googleIosClientId: "ios" },
    });

    const core = await import("@octopon/core/config-server");
    expect(core.loadConfigProjectEnv).toHaveBeenCalledWith(
      `${process.cwd()}/Config.project`,
    );
    expect(core.logServiceStartupBanner).toHaveBeenCalledWith("WebUI");
  });

  it.each([Env.STAGING, Env.PRODUCTION])(
    "needs a real key in %s",
    async (env) => {
      await expect(read(env, "FAKEFAKE")).rejects.toThrow(
        `A real SESSION_COOKIE_SECRET is required when ENV=${env}`,
      );
      await expect(read(env, "")).rejects.toThrow("A real");

      vi.stubEnv("SESSION_COOKIE_SECURE", "true");
      expect(await read(env, "a-real-one")).toMatchObject({
        sessionCookieSecure: true,
        sessionCookieSecret: "a-real-one",
      });
    },
  );
});
