// @vitest-environment node
import { describe, expect, it } from "vitest";

import { shellViteConfig } from "#/shell/vite";

const OPTIONS = {
  outDir: "/app/dist",
  adapter: "/app/adapter.ts",
  base: "./",
  publicName: "The Product",
  define: { __APP__: '"it"' },
};

describe("how the pages are built into an app", () => {
  it("is with the adapter of the app, and what that needs", () => {
    const config = shellViteConfig({ ...OPTIONS, isLocal: false });

    expect(config).toMatchObject({
      base: "./",
      build: { outDir: "/app/dist" },
      define: { __APP__: '"it"' },
    });
    expect(config.resolve?.alias).toContainEqual({
      find: "#adapter",
      replacement: "/app/adapter.ts",
    });
  });

  it.each([
    [true, 60_000],
    [false, 15_000],
  ])("waits longer for a local server: %s", (isLocal, loadTimeoutMs) => {
    const { define } = shellViteConfig({ ...OPTIONS, isLocal });

    expect(JSON.parse(define?.__SHELL__)).toEqual({
      publicName: "The Product",
      loadTimeoutMs,
    });
  });
});
