// What the shared pages need of the desktop app: see `#adapter` in `src/shell/env.d.ts`.

export async function init(): Promise<void> {}

export async function frontDoorUrl(): Promise<string> {
  return __DESKTOP__.frontDoorUrl;
}

/** Without a window, the app quits. */
export function quit(): void {
  window.close();
}
