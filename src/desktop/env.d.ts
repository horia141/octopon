/// <reference types="vite/client" />

/** What the app knows of its server and itself. Set by `vite.config.ts` when it is built. */
declare const __DESKTOP__: {
  publicName: string;
  /** Where the web UI is. */
  webUiUrl: string;
  /** The page of it that the app opens first, which says what the app is. */
  frontDoorUrl: string;
  windowWidth: number;
  windowHeight: number;
};
