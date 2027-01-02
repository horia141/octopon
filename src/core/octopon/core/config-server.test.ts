// @vitest-environment node
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

import { config } from "dotenv";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("dotenv", () => ({ config: vi.fn() }));

async function load() {
  vi.resetModules();
  return await import("#/core/config-server");
}

describe("the config of a site", () => {
  let folder: string;

  beforeEach(() => {
    folder = mkdtempSync(join(tmpdir(), "octopon-config-"));
    vi.stubEnv("PUBLIC_NAME", "The Product");
    vi.stubEnv("DESCRIPTION", "What it does");
    vi.stubEnv("UNIVERSE", "dev");
    vi.stubEnv("ENV", "local");
    vi.stubEnv("INSTANCE", "ada");
    vi.stubEnv("VERSION", "1.2.3");
    vi.stubEnv("AUTH_PROVIDER", "local");
    vi.stubEnv("NOTIFICATIONS", "push");
    vi.stubEnv("AGENT", "pretend");
    vi.stubEnv("HOSTED_GLOBAL_WEBUI_URL", "https://app.example.com");
  });

  afterEach(() => {
    vi.unstubAllEnvs();
    rmSync(folder, { recursive: true });
  });

  it("has what is the same for every program, from Config.global", async () => {
    const { GLOBAL_PROPERTIES } = await load();

    expect(config).toHaveBeenCalledWith({
      path: `${process.cwd()}/../Config.global`,
      quiet: true,
    });
    expect(GLOBAL_PROPERTIES).toEqual({
      publicName: "The Product",
      description: "What it does",
      universe: "dev",
      env: "local",
      instance: "ada",
      version: "1.2.3",
      authProvider: "local",
      notificationsBackend: "push",
      agentBackend: "pretend",
      hostedGlobalWebUiUrl: "https://app.example.com",
    });
  });

  it("has what is only for that site, and its keys if it has any", async () => {
    const { loadConfigProjectEnv } = await load();
    const path = join(folder, "Config.project");

    vi.mocked(config).mockClear();
    loadConfigProjectEnv(path);
    expect(vi.mocked(config).mock.calls).toEqual([[{ path, quiet: true }]]);

    writeFileSync(`${path}.secret`, "KEY=1");
    vi.mocked(config).mockClear();
    loadConfigProjectEnv(path);
    expect(vi.mocked(config).mock.calls).toEqual([
      [{ path, quiet: true }],
      [{ path: `${path}.secret`, override: true, quiet: true }],
    ]);
  });

  it("is said when the site starts", async () => {
    const said = vi.spyOn(console, "log").mockImplementation(() => undefined);
    const { logServiceStartupBanner } = await load();

    logServiceStartupBanner("WebUI");

    const lines = said.mock.calls.map(([line]) => line);
    expect(lines).toContain("Starting The Product WebUI:");
    expect(lines).toContain("  Instance: ada");
  });
});
