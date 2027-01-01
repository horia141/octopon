import {
  Alert,
  Button,
  FormControlLabel,
  Switch,
  Typography,
} from "@mui/material";
import {
  type DeviceNotifications as DeviceNotificationsData,
  PushAnswer,
} from "@octopon/webapi-client";
import { useContext } from "react";
import { useFetcher } from "react-router";

import { GlobalPropertiesContext } from "#/core/config-client";
import {
  type ActionResult,
  isNoErrorSomeData,
} from "#/core/infra/action-result";
import { GlobalError } from "#/core/infra/component/errors";
import { InlineRowField } from "#/core/infra/component/inline-row";
import {
  type InlineRow,
  useInlineRow,
} from "#/core/infra/component/use-inline-row";
import { useTurnOnNotifications } from "#/core/notifications/component/turn-on-notifications";
import type { PushOffering } from "#/core/notifications/push-offering";

interface DeviceNotificationsProps {
  /** The page of the device, whose action takes what is chosen here. */
  action: string;
  /** Whether it gets any, or undefined if they were never turned on for it. */
  notifications: DeviceNotificationsData | undefined;
  /** Whether it is the one that the page is open on. */
  isCurrent: boolean;
  offering: PushOffering;
  inputsEnabled: boolean;
}

/** Whether a device gets notifications: they are on, and there is somewhere to send them. */
export function isNotified(device: DeviceNotificationsData): boolean {
  return device.is_on && device.is_connected;
}

/** Whether a device gets notifications, and the ways to change that and to try it. */
export function DeviceNotifications(props: DeviceNotificationsProps) {
  const { notifications } = props;

  return (
    <>
      {props.isCurrent ? (
        <SwitchThisDevice {...props} />
      ) : (
        <SwitchOtherDevice {...props} />
      )}
      {notifications?.is_on && (
        <SendTest
          action={props.action}
          isConnected={notifications.is_connected}
          inputsEnabled={props.inputsEnabled}
        />
      )}
    </>
  );
}

/** The device that the page is open on, which can say where to send them. */
function SwitchThisDevice(props: DeviceNotificationsProps) {
  const { notifications } = props;
  const isOn = notifications !== undefined && isNotified(notifications);
  const row = useSwitchRow(props.action, isOn);
  const { canTurnOn, whyNot, problem, busy, turnOn } = useTurnOnNotifications(
    props.offering,
  );

  return (
    <>
      <DeviceSwitch
        row={row}
        disabled={!props.inputsEnabled || busy || (!row.value && !canTurnOn)}
        // Asking the browser again, as it may have stopped allowing them.
        onChange={(on) => (on ? void turnOn() : row.commit(false))}
      />
      {problem && <Alert severity="warning">{problem}</Alert>}
      {whyNot && <Typography>{whyNot}</Typography>}
    </>
  );
}

/** Another device, which has to have been turned on from there once. */
function SwitchOtherDevice(props: DeviceNotificationsProps) {
  const { publicName } = useContext(GlobalPropertiesContext);
  const { notifications } = props;
  const row = useSwitchRow(props.action, notifications?.is_on ?? false);

  return (
    <>
      <DeviceSwitch
        row={row}
        disabled={!props.inputsEnabled || notifications === undefined}
        onChange={row.commit}
      />
      {notifications === undefined && (
        <Typography>
          They have to be turned on from the device itself first: open this page
          there.
        </Typography>
      )}
      {notifications?.is_on && !notifications.is_connected && (
        <Typography>
          This device gets none for now: you signed out on it, or it stopped
          taking them. Open {publicName} on it to get them again.
        </Typography>
      )}
    </>
  );
}

function useSwitchRow(action: string, saved: boolean): InlineRow<boolean> {
  return useInlineRow({
    action,
    row: "notifications",
    saved,
    toFields: (isOn: boolean) => ({ isOn: String(isOn) }),
  });
}

function DeviceSwitch(props: {
  row: InlineRow<boolean>;
  disabled: boolean;
  onChange: (isOn: boolean) => void;
}) {
  return (
    <InlineRowField id="notifications" label="On or off" row={props.row}>
      <FormControlLabel
        control={
          <Switch
            checked={props.row.value}
            onChange={(event) => props.onChange(event.target.checked)}
            disabled={props.disabled}
          />
        }
        label="Notifications on this device"
      />
    </InlineRowField>
  );
}

function SendTest(props: {
  action: string;
  isConnected: boolean;
  inputsEnabled: boolean;
}) {
  const fetcher = useFetcher<ActionResult<{ answer: PushAnswer }>>();
  const answer =
    fetcher.state === "idle" && fetcher.data && isNoErrorSomeData(fetcher.data)
      ? fetcher.data.data.answer
      : undefined;
  // What was found out about a device says nothing once that changed.
  const isAnswerOfNow =
    (answer === PushAnswer.DEVICE_GONE) === !props.isConnected;

  return (
    <>
      {props.isConnected && (
        <div>
          <Button
            variant="outlined"
            disabled={fetcher.state !== "idle" || !props.inputsEnabled}
            // The panel that it is in is a form already, so it can't have its own.
            onClick={() =>
              void fetcher.submit(
                { intent: "send-test" },
                { method: "post", action: props.action },
              )
            }
          >
            Send a test
          </Button>
        </div>
      )}
      <GlobalError actionResult={fetcher.data} />
      {answer && isAnswerOfNow && (
        <Alert severity={answer === PushAnswer.SENT ? "success" : "warning"}>
          {answerText(answer)}
        </Alert>
      )}
    </>
  );
}

function answerText(answer: PushAnswer): string {
  switch (answer) {
    case PushAnswer.SENT:
      return "Sent. It should show up on the device in a moment. If it doesn't, check that its settings allow notifications.";
    case PushAnswer.DEVICE_GONE:
      return "The device no longer takes notifications. Turn them on again from it.";
    case PushAnswer.TRY_AGAIN:
      return "It could not be sent right now. Try again in a while.";
  }
}
