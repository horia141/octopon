// The vitest config for the unit tests of every TypeScript package (`mise run test`). Each
// package is a project, and keeps a config of its own for its aliases and environment.
import path from "node:path";

import { defineConfig } from "vitest/config";

const ROOT = path.resolve(import.meta.dirname, "../../..");

export default defineConfig({
  root: ROOT,
  test: {
    projects: ["src/**/vitest.config.ts"],
    coverage: {
      provider: "v8",
      reportsDirectory: path.join(ROOT, ".build-cache/test/coverage/ts"),
      reporter: ["text", "html"],
      reportOnFailure: true,
      include: ["src/**/*.{ts,tsx}", "src/webui/public/**/*.js"],
      exclude: [
        "**/*.test.*",
        "**/*.config.*",
        "**/*.d.ts",
        // What tests are built on, which is not tested itself.
        "**/testing/**",
        "**/build/**",
        "**/.react-router/**",
      ],
      // The share of the lines that has to run. Never lower it to let a change in.
      thresholds: { lines: 94.5 },
    },
  },
});
