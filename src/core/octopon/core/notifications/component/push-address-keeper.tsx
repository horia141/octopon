import { OctoponNotificationsBackend } from "@octopon/webapi-client";
import { useContext, useEffect } from "react";
import { useFetcher } from "react-router";

import { GlobalPropertiesContext } from "#/core/config-client";
import { FrontDoorInfoContext } from "#/core/infra/frontdoor-info-context";
import { DEVICE_NOTIFICATIONS_PATH } from "#/core/infra/routes";
import {
  currentPushAddress,
  pushAddressMark,
} from "#/core/notifications/web-push";

interface PushAddressKeeperProps {
  userRefId: string;
  /** The mark of the address that the server was last told of, if any. */
  lastMark: string | undefined;
}

/**
 * Tells the server when this device gets its notifications somewhere new: the push
 * service moved it, or somebody signed in on it. It turns nothing on, and shows
 * nothing.
 */
export function PushAddressKeeper(props: PushAddressKeeperProps) {
  const { userRefId, lastMark } = props;
  const { notificationsBackend } = useContext(GlobalPropertiesContext);
  const { appShell } = useContext(FrontDoorInfoContext);
  const { submit } = useFetcher();

  useEffect(() => {
    if (notificationsBackend !== OctoponNotificationsBackend.PUSH) {
      return;
    }
    let cancelled = false;

    async function tellIfNew() {
      const pushAddress = await currentPushAddress(appShell);
      if (pushAddress === undefined) {
        return;
      }
      const mark = pushAddressMark(userRefId, pushAddress);
      if (!cancelled && mark !== lastMark) {
        await submit(
          { intent: "reconnect", pushAddress, mark },
          { method: "post", action: DEVICE_NOTIFICATIONS_PATH },
        );
      }
    }

    tellIfNew().catch((error: unknown) =>
      console.error("Could not check the push address", error),
    );
    return () => {
      cancelled = true;
    };
  }, [appShell, lastMark, notificationsBackend, submit, userRefId]);

  return null;
}
