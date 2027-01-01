import { useContext, useEffect } from "react";
import { useNavigate } from "react-router";

import { FrontDoorInfoContext } from "#/core/infra/frontdoor-info-context";
import { onNotificationOpened } from "#/core/notifications/push";

const HOME = "/app";

/** Goes to the page that a notification is about, once it is clicked or tapped. It shows nothing. */
export function NotificationOpener() {
  const frontDoor = useContext(FrontDoorInfoContext);
  const navigate = useNavigate();

  useEffect(
    () =>
      onNotificationOpened(frontDoor, (path) => {
        const url = pageOf(path);
        // What may be half written on that very page stays.
        if (url.pathname !== window.location.pathname) {
          void navigate(url.pathname + url.search);
        }
      }),
    [frontDoor, navigate],
  );

  return null;
}

/** A page of ours, whatever the notification says. */
function pageOf(path: unknown): URL {
  const home = new URL(HOME, window.location.origin);
  if (typeof path !== "string" || !URL.canParse(path, home)) {
    return home;
  }
  const url = new URL(path, home);
  return url.origin === home.origin ? url : home;
}
