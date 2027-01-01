import path from "node:path";

import { defineConfig } from "vitest/config";

// What the build takes from the config. The tests have their own, and never depend on it.
const TEST_MOBILE: typeof __MOBILE__ = {
  clientVersion: "1.2.3",
  webUiUrl: "https://app.example.com",
  hasFirebase: true,
};

export default defineConfig({
  define: { __MOBILE__: JSON.stringify(TEST_MOBILE) },
  resolve: {
    alias: [
      {
        find: /^~\//,
        replacement: `${path.join(import.meta.dirname, "src")}/`,
      },
      {
        find: /^(#\/core|@octopon\/core)\//,
        replacement: `${path.join(import.meta.dirname, "../core/octopon/core")}/`,
      },
    ],
  },
  test: {
    name: "mobile",
    environment: "happy-dom",
    include: ["src/**/*.test.ts"],
  },
});
