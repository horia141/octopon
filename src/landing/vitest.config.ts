import path from "node:path";

import { defineConfig } from "vitest/config";

const HERE = import.meta.dirname;

// What the build takes from the config. The tests have their own, and never depend on it.
const TEST_LANDING = {
  publicName: "The Product",
  description: "What it does",
  appUrl: "https://app.example.com",
};

// With the same aliases as the site, and without the React Router plugin.
export default defineConfig({
  define: { __LANDING__: JSON.stringify(TEST_LANDING) },
  resolve: {
    alias: [{ find: /^~\//, replacement: `${path.resolve(HERE, "app")}/` }],
  },
  test: {
    name: "landing",
    environment: "happy-dom",
    include: ["app/**/*.test.{ts,tsx}"],
    setupFiles: [path.resolve(HERE, "../core/octopon/core/testing/setup.ts")],
  },
});
