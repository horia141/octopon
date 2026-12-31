import { readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { parseEnv } from "node:util";

import { reactRouter } from "@react-router/dev/vite";
import { defineConfig } from "vite";

const HERE = path.dirname(fileURLToPath(import.meta.url));

// The site is static, so what it says and where its links lead is decided when it is built. Each
// setting is read from the environment first, as `run:srv` gives them, and then from
// `src/Config.global`. The build stops if one is missing: a page whose links lead nowhere is
// worse than no page.
const GLOBAL = parseEnv(
  readFileSync(path.resolve(HERE, "../Config.global"), "utf-8"),
);

function requiredSetting(name: string): string {
  const value = process.env[name] ?? GLOBAL[name];
  if (value === undefined || value === "") {
    throw new Error(
      `The landing page needs ${name}: set it in the environment or in src/Config.global`,
    );
  }
  return value;
}

const LANDING = {
  publicName: requiredSetting("PUBLIC_NAME"),
  description: requiredSetting("DESCRIPTION"),
  appUrl: requiredSetting("WEBUI_URL"),
};

export default defineConfig({
  server: {
    // Only for this machine.
    host: "127.0.0.1",
    port: process.env.PORT ? parseInt(process.env.PORT, 10) : undefined,
    strictPort: true,
  },
  define: { __LANDING__: JSON.stringify(LANDING) },
  resolve: {
    alias: [{ find: /^~\//, replacement: `${path.resolve(HERE, "app")}/` }],
  },
  plugins: [reactRouter()],
});
