import { dayOf } from "@octopon/core/common/timestamp";
import {
  noErrorNoData,
  noErrorSomeData,
} from "@octopon/core/infra/action-result";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { makeLeafErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { GlobalError } from "@octopon/core/infra/component/errors";
import {
  InlineTextRow,
  needsText,
} from "@octopon/core/infra/component/inline-text-row";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { ReadOnlyField } from "@octopon/core/infra/component/read-only-field";
import { SectionCard } from "@octopon/core/infra/component/section-card";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import {
  handleActionApiError,
  handleLoaderApiError,
} from "@octopon/core/infra/errors.server";
import {
  ACCOUNT_PATH,
  devicePath,
  RefIdSchema,
} from "@octopon/core/infra/routes";
import type { StrataLabelInput } from "@octopon/core/infra/strata/strata-label";
import { TopLevelInfoContext } from "@octopon/core/infra/top-level-context";
import { DeviceNotifications } from "@octopon/core/notifications/component/device-notifications";
import { loadNotifications } from "@octopon/core/notifications/notifications.server";
import { lastSeenOn } from "@octopon/core/users/sub/device/component/device-list";
import { loadDeviceCookie } from "@octopon/core/users/sub/device/device-cookie.server";
import { deviceKind } from "@octopon/core/users/sub/device/device-name";
import type { LoadDeviceResult } from "@octopon/webapi-client";
import { useContext } from "react";
import type { ActionFunctionArgs, LoaderFunctionArgs } from "react-router";
import { useActionData, useLoaderData, useNavigation } from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

const ParamsSchema = z.object({ deviceId: RefIdSchema });

const DeviceFormSchema = z.union([
  // The rows that save themselves.
  z.object({
    intent: z.literal("row"),
    row: z.literal("name"),
    name: z.string(),
  }),
  z.object({
    intent: z.literal("row"),
    row: z.literal("notifications"),
    isOn: z.enum(["true", "false"]),
  }),
  z.object({ intent: z.literal("send-test") }),
]);

export const handle = {
  displayType: DisplayType.LEAF,
  label: ({ loaderData }: StrataLabelInput) =>
    (loaderData as LoadDeviceResult | undefined)?.device.name ?? "Device",
};

export async function loader({ request, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { deviceId } = ParamsSchema.parse(params);
    const [{ device }, { id: currentDeviceId }, notifications] =
      await Promise.all([
        apiClient.useCase.loadDevice({ ref_id: deviceId }),
        loadDeviceCookie(request),
        loadNotifications(apiClient),
      ]);
    return {
      device,
      isCurrent: device.device_id === currentDeviceId,
      notifications,
    };
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export async function action({ request, params }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { deviceId } = ParamsSchema.parse(params);
    const form = await parseForm(request, DeviceFormSchema);
    if (form.intent === "send-test") {
      return noErrorSomeData(
        await apiClient.useCase.sendTestNotification({
          device_ref_id: deviceId,
        }),
      );
    }

    switch (form.row) {
      case "name":
        await apiClient.useCase.renameDevice({
          ref_id: deviceId,
          name: form.name,
        });
        break;
      case "notifications":
        await apiClient.useCase.switchDeviceNotifications({
          device_ref_id: deviceId,
          is_on: form.isOn === "true",
        });
        break;
    }
    return noErrorNoData();
  } catch (error) {
    return handleActionApiError(error);
  }
}

/** One of the devices of somebody, which they can rename and switch notifications on for. */
export default function AccountDevice() {
  const { device, isCurrent, notifications } = useLoaderData<typeof loader>();
  const { user } = useContext(TopLevelInfoContext);
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const inputsEnabled = navigation.state === "idle";

  return (
    <EntityPanel
      kind="leaf"
      key={device.ref_id}
      fakeKey={`account/devices/${device.ref_id}`}
      returnLocation={ACCOUNT_PATH}
      inputsEnabled={inputsEnabled}
    >
      <GlobalError actionResult={actionData} />

      <SectionCard title={device.name}>
        <InlineTextRow
          action={devicePath(device.ref_id)}
          row="name"
          field="name"
          label="Name"
          saved={device.name}
          inputsEnabled={inputsEnabled}
          validate={needsText("A device needs a name")}
          maxLength={100}
        />
        <ReadOnlyField
          id="device-kind"
          label="What it is"
          value={deviceKind(device)}
        />
        <ReadOnlyField
          id="device-first-used"
          label="First used"
          value={dayOf(device.created_time, user.timezone)}
        />
        <ReadOnlyField
          id="device-last-used"
          label="Last used"
          value={lastSeenOn(device)}
        />
      </SectionCard>

      {notifications !== null && (
        <SectionCard title="Notifications" lends={false}>
          <DeviceNotifications
            action={devicePath(device.ref_id)}
            notifications={notifications.devices.find(
              (it) => it.device_ref_id === device.ref_id,
            )}
            isCurrent={isCurrent}
            publicKey={notifications.publicKey}
            inputsEnabled={inputsEnabled}
          />
        </SectionCard>
      )}
    </EntityPanel>
  );
}

export const ErrorBoundary = makeLeafErrorBoundary(() => ACCOUNT_PATH, {
  notFound: () => "You have no such device.",
  error: () => "Something went wrong with opening this device.",
});
