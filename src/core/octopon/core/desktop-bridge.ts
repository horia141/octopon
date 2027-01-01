/**
 * What the desktop app gives the web UI, and only it, for what a page can't do by itself. It is
 * there as `window.octoponDesktop` in an app that lists a `ShellFeature` that needs it. What gives it
 * is `preload.ts` of the desktop app.
 */
export interface DesktopBridge {
  /** Asks the Mac where the app gets its notifications, which has it ask the user the first time. */
  pushToken(): Promise<string>;
  /**
   * Calls back with the path that a notification opens, when one is clicked. One that opened the app
   * waits for this. Gives what stops it.
   */
  onNotificationClick(listener: (path: string) => void): () => void;
}

declare global {
  interface Window {
    octoponDesktop?: DesktopBridge;
  }
}
