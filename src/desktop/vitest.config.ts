import path from "node:path";

import { defineConfig } from "vitest/config";

const HERE = import.meta.dirname;

// What the build takes from the config. The tests have their own, and never depend on it.
const TEST_DESKTOP: typeof __DESKTOP__ = {
  publicName: "The Product",
  webUiUrl: "https://app.example.com",
  frontDoorUrl: "https://app.example.com/frontdoor?clientVersion=1.2.3",
  windowWidth: 1200,
  windowHeight: 800,
};

export default defineConfig({
  define: { __DESKTOP__: JSON.stringify(TEST_DESKTOP) },
  resolve: {
    alias: [
      { find: /^~\//, replacement: `${path.join(HERE, "src")}/` },
      {
        find: /^#\/shell\//,
        replacement: `${path.resolve(HERE, "../shell")}/`,
      },
      {
        find: /^@octopon\/core\//,
        replacement: `${path.resolve(HERE, "../core/octopon/core")}/`,
      },
    ],
  },
  test: {
    name: "desktop",
    // Most of it runs in Node, as the main process of Electron does.
    environment: "node",
    include: ["src/**/*.test.ts"],
  },
});
