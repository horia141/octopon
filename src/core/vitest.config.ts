import path from "node:path";

import { defineConfig } from "vitest/config";

const CORE_DIR = path.join(import.meta.dirname, "octopon/core");

export default defineConfig({
  resolve: { alias: { "#/core": CORE_DIR } },
  test: {
    name: "core",
    // A page as in a browser. A test of server code asks for Node with
    // `// @vitest-environment node`.
    environment: "happy-dom",
    include: ["octopon/core/**/*.test.{ts,tsx}"],
    setupFiles: [path.join(CORE_DIR, "testing/setup.ts")],
  },
});
