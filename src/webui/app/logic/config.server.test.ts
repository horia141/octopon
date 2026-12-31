// @vitest-environment node
import {
  loadConfigProjectEnv,
  logServiceStartupBanner,
} from "@octopon/core/config-server";
import { afterEach, describe, expect, it, vi } from "vitest";

vi.mock("@octopon/core/config-server", () => ({
  loadConfigProjectEnv: vi.fn(),
  logServiceStartupBanner: vi.fn(),
}));

describe("the config of the web UI", () => {
  afterEach(() => {
    vi.unstubAllEnvs();
  });

  it("is read from its own file and the environment, and said", async () => {
    vi.stubEnv("WEBAPI_SERVER_HOST", "webapi");
    vi.stubEnv("WEBAPI_SERVER_PORT", "8104");

    const { SERVICE_PROPERTIES } = await import("~/logic/config.server");

    expect(loadConfigProjectEnv).toHaveBeenCalledWith(
      `${process.cwd()}/Config.project`,
    );
    expect(logServiceStartupBanner).toHaveBeenCalledWith("WebUI");
    expect(SERVICE_PROPERTIES).toEqual({
      webApiServerUrl: "http://webapi:8104",
    });
  });
});
