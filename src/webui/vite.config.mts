import path from "node:path";
import { fileURLToPath } from "node:url";

import { reactRouter } from "@react-router/dev/vite";
import { defineConfig } from "vite";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const CORE_DIR = path.resolve(HERE, "../core/octopon/core");

export default defineConfig({
  // Each instance has what Vite makes for it with the rest that it has, as two can run at once.
  cacheDir: process.env.INSTANCE
    ? path.resolve(HERE, "../../.build-cache/run", process.env.INSTANCE, "vite")
    : undefined,
  server: {
    // Only for this machine.
    host: "127.0.0.1",
    // And through a tunnel, for who tries signing in with Apple.
    allowedHosts: process.env.HOSTED_GLOBAL_WEBUI_URL
      ? [new URL(process.env.HOSTED_GLOBAL_WEBUI_URL).hostname]
      : [],
    port: process.env.PORT ? parseInt(process.env.PORT, 10) : undefined,
    strictPort: true,
  },
  resolve: {
    // One copy of each of these, whichever package imported it. MUI ships both an ESM and a
    // CommonJS build with no `exports` map, so without a fixed main field the server can end up
    // with two copies and two theme contexts.
    dedupe: [
      "react",
      "react-dom",
      "react-router",
      "@mui/material",
      "@mui/system",
      "@mui/private-theming",
      "@mui/styled-engine",
      "@emotion/react",
      "@emotion/styled",
    ],
    mainFields: ["module", "main"],
    alias: [
      { find: /^~\//, replacement: `${path.resolve(HERE, "app")}/` },
      { find: /^#\/core\//, replacement: `${CORE_DIR}/` },
      { find: /^@octopon\/core\//, replacement: `${CORE_DIR}/` },
    ],
  },
  // What the pages pull in is found and pre-bundled at startup. Vite otherwise discovers it one
  // page at a time, and each discovery reloads the page, which can leave two copies of React in it.
  optimizeDeps: {
    // At every start, and not only when the lockfile changed: a page can also need more than it
    // did of a package that was there already, such as another icon.
    force: true,
    entries: ["app/**/*.{ts,tsx}", "!app/**/*.test.{ts,tsx}"],
    // The client is a linked CommonJS package, which is only converted when it is named. The rest
    // is what only React Router and the compiler add.
    include: [
      "@octopon/webapi-client",
      "react-dom/client",
      "react-router/dom",
      "react/jsx-dev-runtime",
      "react/jsx-runtime",
    ],
  },
  ssr: {
    // Let Node load the CommonJS API client itself, rather than having Vite inline a linked
    // workspace package.
    external: ["@octopon/webapi-client"],
    noExternal: [
      // MUI's ESM builds use directory imports, which Node's ESM loader rejects.
      /^@mui\//,
      // Emotion has to travel with MUI: MUI's components read the theme from emotion's own
      // context, so a second copy of it leaves them with the default theme.
      /^@emotion\//,
    ],
  },
  plugins: [reactRouter()],
});
