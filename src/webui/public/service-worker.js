// Shows the notifications that we push to a browser, and opens ThoughtForge on a click. It does
// only that: it keeps nothing and handles no request, so it never stands between the app and the
// server.
//
// The browser wakes it with no page open, so it can't count on one, and it never calls the server:
// all it needs is in the push.

const NAME = "ThoughtForge";
const HOME = "/app";

self.addEventListener("install", () => {
  // There is nothing that an older version holds on to, so a new one starts at once.
  self.skipWaiting();
});

self.addEventListener("push", (event) => {
  const { title, text, path } = readPush(event.data);
  event.waitUntil(
    self.registration.showNotification(title, { body: text, data: { path } }),
  );
});

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  event.waitUntil(open(event.notification.data?.path));
});

/** What a push says. A browser wants something shown for each, so never nothing. */
function readPush(data) {
  try {
    const { title, text, path } = data.json();
    return { title: title || NAME, text: text || "", path };
  } catch {
    return { title: NAME, text: `Open ${NAME} to see what is new.` };
  }
}

/** Goes to the page in the tab that we are open in, or in a new one if there is none. */
async function open(path) {
  const url = urlWithinOurs(path);
  // The one last used comes first. All we can tell of it is the address that it was loaded with,
  // and not the page that it is on by now.
  const [tab] = await self.clients.matchAll({
    type: "window",
    // A tab from before this worker was there counts too.
    includeUncontrolled: true,
  });
  if (!tab) {
    await self.clients.openWindow(url.href);
    return;
  }
  await tab.focus();
  // The tab goes there by itself (`NotificationOpener`), without loading again.
  tab.postMessage({ type: "open-page", path: url.pathname + url.search });
}

/** A page of ours, whatever the push says. */
function urlWithinOurs(path) {
  const home = new URL(HOME, self.location.origin);
  try {
    const url = new URL(path ?? HOME, self.location.origin);
    return url.origin === home.origin ? url : home;
  } catch {
    return home;
  }
}
