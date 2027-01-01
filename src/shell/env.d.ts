/// <reference types="vite/client" />

/** What the pages know of the app that they are in. Set by `vite.ts` when they are built. */
declare const __SHELL__: {
  publicName: string;
  /** How long to wait for the server before giving up on it. */
  loadTimeoutMs: number;
};

/** What differs between the apps. Each has a file with this, and its build puts it here. */
declare module "#adapter" {
  /** What there is to do once a page of ours is there. */
  export function init(): Promise<void>;
  /** The address of the front door of the web UI, which says what the app is. */
  export function frontDoorUrl(): Promise<string>;
  /** Quits the app, or null where that is not for a page to do. */
  export const quit: (() => void) | null;
}
