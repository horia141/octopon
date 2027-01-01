import path from "node:path";

import { defineConfig } from "vitest/config";

const HERE = import.meta.dirname;
const CORE_DIR = path.resolve(HERE, "../core/octopon/core");

// The pages have an adapter and settings of the tests, in place of those of an app.
export default defineConfig({
  define: {
    __SHELL__: JSON.stringify({
      publicName: "The Product",
      loadTimeoutMs: 10_000,
    }),
  },
  resolve: {
    alias: [
      { find: "#adapter", replacement: path.join(HERE, "testing/adapter.ts") },
      { find: /^#\/shell\//, replacement: `${HERE}/` },
      { find: /^#\/core\//, replacement: `${CORE_DIR}/` },
    ],
  },
  test: {
    name: "shell",
    environment: "happy-dom",
    include: ["**/*.test.ts"],
    setupFiles: [path.join(CORE_DIR, "testing/setup.ts")],
  },
});
