import path from "node:path";

import { defineConfig, type UserConfig } from "vite";

const HERE = import.meta.dirname;
const PAGES_DIR = path.join(HERE, "pages");

// A web UI on the machine of a developer can take a while to start. One that can't be
// reached at all is noticed much sooner, by what the page runs in.
const LOCAL_LOAD_TIMEOUT_MS = 60_000;
const LOAD_TIMEOUT_MS = 15_000;

interface ShellOptions {
  /** Where the pages go. */
  outDir: string;
  /** The file of the app with what `#adapter` has. */
  adapter: string;
  /** `./` where the pages are opened as files, and `/` otherwise. */
  base: string;
  publicName: string;
  isLocal: boolean;
  /** What the adapter needs from the config. */
  define: Record<string, string>;
}

/** How Vite builds the shared pages into an app. */
export function shellViteConfig(options: ShellOptions): UserConfig {
  // As `env.d.ts` has it.
  const shell = {
    publicName: options.publicName,
    loadTimeoutMs: options.isLocal ? LOCAL_LOAD_TIMEOUT_MS : LOAD_TIMEOUT_MS,
  };
  return defineConfig({
    root: PAGES_DIR,
    base: options.base,
    publicDir: false,
    build: {
      outDir: options.outDir,
      emptyOutDir: true,
      rollupOptions: {
        input: ["index.html", "error.html"].map((page) =>
          path.join(PAGES_DIR, page),
        ),
      },
    },
    resolve: {
      alias: [
        { find: "#adapter", replacement: options.adapter },
        { find: /^#\/shell\//, replacement: `${HERE}/` },
        {
          find: /^(#\/core|@octopon\/core)\//,
          replacement: `${path.resolve(HERE, "../core/octopon/core")}/`,
        },
      ],
    },
    define: { ...options.define, __SHELL__: JSON.stringify(shell) },
  });
}
