// Where Google and Apple ask somebody who they are. They send them back to the web UI.
const SIGN_IN_ORIGINS = [
  "https://accounts.google.com",
  "https://appleid.apple.com",
];

// Anything else could open whatever program the machine has for it, or a file.
const OUTSIDE_PROTOCOLS = ["https:", "http:", "mailto:"];

/** Whether a page may be opened inside of the app, from the one that is open now. */
export function mayOpenInside(
  to: string,
  from: string,
  webUiUrl: string,
): boolean {
  const { protocol, origin } = new URL(to);
  const opener = new URL(from);
  if (protocol === "file:") {
    return opener.protocol === "file:";
  }
  return (
    origin === new URL(webUiUrl).origin ||
    SIGN_IN_ORIGINS.includes(origin) ||
    // On the way through signing in, they may have more places to go to.
    (protocol === "https:" && SIGN_IN_ORIGINS.includes(opener.origin))
  );
}

/** Whether an address may be given to the machine, to open with what it has for it. */
export function mayOpenOutside(to: string): boolean {
  return URL.canParse(to) && OUTSIDE_PROTOCOLS.includes(new URL(to).protocol);
}
