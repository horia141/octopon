import path from "node:path";

import { defineConfig } from "vitest/config";

const HERE = import.meta.dirname;
const CORE_DIR = path.resolve(HERE, "../core/octopon/core");

// With the same aliases as the app, and without the React Router plugin.
export default defineConfig({
  resolve: {
    alias: [
      { find: /^~\//, replacement: `${path.resolve(HERE, "app")}/` },
      { find: /^#\/core\//, replacement: `${CORE_DIR}/` },
      { find: /^@octopon\/core\//, replacement: `${CORE_DIR}/` },
    ],
  },
  test: {
    name: "webui",
    environment: "happy-dom",
    include: ["app/**/*.test.{ts,tsx}", "public/**/*.test.js"],
    setupFiles: [path.join(CORE_DIR, "testing/setup.ts")],
  },
});
