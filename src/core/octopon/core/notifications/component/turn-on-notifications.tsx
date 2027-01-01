import { Alert, Button, Typography } from "@mui/material";
import { useCallback, useContext, useEffect, useState } from "react";
import { useFetcher } from "react-router";

import { GlobalPropertiesContext } from "#/core/config-client";
import type {
  NoErrorNoData,
  SomeErrorNoData,
} from "#/core/infra/action-result";
import { FrontDoorInfoContext } from "#/core/infra/frontdoor-info-context";
import { DEVICE_NOTIFICATIONS_PATH } from "#/core/infra/routes";
import { TopLevelInfoContext } from "#/core/infra/top-level-context";
import {
  pushAddressMark,
  pushSupport,
  subscribeToPush,
} from "#/core/notifications/push";
import type { PushOffering } from "#/core/notifications/push-offering";
import { PushSupport, whyNotOf } from "#/core/notifications/push-support";

interface TurningOnNotifications {
  /** Whether they can be turned on here, or undefined until the page can tell. */
  canTurnOn: boolean | undefined;
  /** Why they can't, for the user to do something about. */
  whyNot?: string;
  /** What went wrong the last time. */
  problem?: string;
  /** Whether they are being turned on. */
  busy: boolean;
  /** Turns them on. It has to come from a click, or browsers don't ask. */
  turnOn: () => Promise<void>;
}

/** Turns notifications on for the device that the page is open on. */
export function useTurnOnNotifications(
  offering: PushOffering,
): TurningOnNotifications {
  const { publicName } = useContext(GlobalPropertiesContext);
  const frontDoor = useContext(FrontDoorInfoContext);
  const { user } = useContext(TopLevelInfoContext);
  const fetcher = useFetcher<NoErrorNoData | SomeErrorNoData>();
  // Only the device can tell, so the server draws nothing of this.
  const [support, setSupport] = useState<PushSupport>();
  const [subscribing, setSubscribing] = useState(false);
  const [problem, setProblem] = useState<string>();

  const check = useCallback(
    () =>
      pushSupport(frontDoor, offering)
        .then(setSupport)
        .catch((error: unknown) =>
          console.error("Could not tell if notifications work here", error),
        ),
    [frontDoor, offering],
  );
  useEffect(() => {
    void check();
    // Again when they are back, as they may have been to the settings meanwhile.
    document.addEventListener("visibilitychange", check);
    return () => document.removeEventListener("visibilitychange", check);
  }, [check]);

  async function turnOn() {
    setSubscribing(true);
    setProblem(undefined);
    const subscribed = await subscribeToPush(frontDoor, offering);
    setSubscribing(false);
    await check();

    switch (subscribed.outcome) {
      case "subscribed":
        await fetcher.submit(
          {
            intent: "turn-on",
            pushAddress: subscribed.pushAddress,
            mark: pushAddressMark(user.ref_id, subscribed.pushAddress),
          },
          { method: "post", action: DEVICE_NOTIFICATIONS_PATH },
        );
        break;
      case "not-allowed":
        setProblem(`${publicName} was not allowed to show notifications.`);
        break;
      case "failed":
        setProblem("Notifications could not be turned on. Try again?");
        break;
    }
  }

  // Such as a push service that we don't know, which is about the address.
  const refused =
    fetcher.state === "idle" && fetcher.data?.theType === "some-error-no-data"
      ? (fetcher.data.globalError ?? Object.values(fetcher.data.fieldErrors)[0])
      : undefined;

  return {
    canTurnOn:
      support === undefined ? undefined : support === PushSupport.READY,
    whyNot: support && whyNotOf(support, publicName),
    problem: problem ?? refused,
    busy: subscribing || fetcher.state !== "idle",
    turnOn,
  };
}

/** The button that turns them on for the device that the page is open on, or why it can't. */
export function TurnOnNotifications(props: {
  offering: PushOffering;
  inputsEnabled: boolean;
}) {
  const { canTurnOn, whyNot, problem, busy, turnOn } = useTurnOnNotifications(
    props.offering,
  );

  return (
    <>
      {problem && <Alert severity="warning">{problem}</Alert>}
      {whyNot && <Typography>{whyNot}</Typography>}
      {canTurnOn && (
        <div>
          <Button
            variant="outlined"
            disabled={busy || !props.inputsEnabled}
            onClick={() => void turnOn()}
          >
            Turn on notifications here
          </Button>
        </div>
      )}
    </>
  );
}
