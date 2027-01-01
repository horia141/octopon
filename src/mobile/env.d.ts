/// <reference types="vite/client" />

/** What the app knows of its server and itself. Set by `vite.config.ts` when it is built. */
declare const __MOBILE__: {
  clientVersion: string;
  /** Where the web UI is. */
  webUiUrl: string;
  /** Whether it is built with what notifications on Android need. */
  hasFirebase: boolean;
};
