import { useEffect } from "react";

import { dayOf } from "#/core/common/timestamp";
import { DEVICE_SEEN_PATH } from "#/core/infra/routes";

interface DeviceSeenKeeperProps {
  timezone: string;
}

/**
 * Says that the device is still used, on each new day of a page that stays open.
 * Loading the page says so for the day it is loaded on, and a tab can go for weeks
 * without loading again. Shows nothing.
 */
export function DeviceSeenKeeper({ timezone }: DeviceSeenKeeperProps) {
  useEffect(() => {
    const today = () => dayOf(new Date().toISOString(), timezone);
    let seenOn = today();

    async function tellIfNewDay() {
      const day = today();
      if (document.visibilityState === "hidden" || day === seenOn) {
        return;
      }
      const before = seenOn;
      // Before asking, so that the next click doesn't ask too.
      seenOn = day;
      try {
        // Not through a fetcher, which would load the page's data again, and put an
        // error in place of the page when a laptop wakes up with no network.
        const response = await fetch(DEVICE_SEEN_PATH, { method: "POST" });
        if (!response.ok) {
          throw new Error(`The answer was ${response.status}`);
        }
      } catch (error) {
        seenOn = before;
        console.error("Could not say that the device is used", error);
      }
    }

    // Coming back to the page, or using one that was never out of sight.
    document.addEventListener("visibilitychange", tellIfNewDay);
    document.addEventListener("pointerdown", tellIfNewDay, true);
    return () => {
      document.removeEventListener("visibilitychange", tellIfNewDay);
      document.removeEventListener("pointerdown", tellIfNewDay, true);
    };
  }, [timezone]);

  return null;
}
