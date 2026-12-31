import path from "node:path";
import { fileURLToPath } from "node:url";

import { reactRouter } from "@react-router/dev/vite";
import { defineConfig } from "vite";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const CORE_DIR = path.resolve(HERE, "../core/octopon/core");

export default defineConfig({
  server: {
    // Only for this machine.
    host: "127.0.0.1",
    port: process.env.PORT ? parseInt(process.env.PORT, 10) : undefined,
    strictPort: true,
  },
  resolve: {
    // One copy of each of these, whichever package imported it.
    dedupe: ["react", "react-dom", "react-router"],
    alias: [
      { find: /^~\//, replacement: `${path.resolve(HERE, "app")}/` },
      { find: /^#\/core\//, replacement: `${CORE_DIR}/` },
      { find: /^@octopon\/core\//, replacement: `${CORE_DIR}/` },
    ],
  },
  ssr: {
    // Let Node load the CommonJS API client itself, rather than having Vite inline a linked
    // workspace package.
    external: ["@octopon/webapi-client"],
  },
  plugins: [reactRouter()],
});
