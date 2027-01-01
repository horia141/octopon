import { dayOf } from "@octopon/core/common/timestamp";
import { noErrorNoData } from "@octopon/core/infra/action-result";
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
import { lastSeenOn } from "@octopon/core/users/sub/device/component/device-list";
import { deviceKind } from "@octopon/core/users/sub/device/device-name";
import type { LoadDeviceResult } from "@octopon/webapi-client";
import { useContext } from "react";
import type { ActionFunctionArgs, LoaderFunctionArgs } from "react-router";
import { useActionData, useLoaderData, useNavigation } from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

const ParamsSchema = z.object({ deviceId: RefIdSchema });

const DeviceFormSchema = z.object({
  intent: z.literal("row"),
  row: z.literal("name"),
  name: z.string(),
});

export const handle = {
  displayType: DisplayType.LEAF,
  label: ({ loaderData }: StrataLabelInput) =>
    (loaderData as LoadDeviceResult | undefined)?.device.name ?? "Device",
};

export async function loader({ request, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { deviceId } = ParamsSchema.parse(params);
    return await apiClient.useCase.loadDevice({ ref_id: deviceId });
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export async function action({ request, params }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { deviceId } = ParamsSchema.parse(params);
    const { name } = await parseForm(request, DeviceFormSchema);
    await apiClient.useCase.renameDevice({ ref_id: deviceId, name });
    return noErrorNoData();
  } catch (error) {
    return handleActionApiError(error);
  }
}

/** One of the devices of somebody, which they can rename. */
export default function AccountDevice() {
  const { device } = useLoaderData<typeof loader>();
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
    </EntityPanel>
  );
}

export const ErrorBoundary = makeLeafErrorBoundary(() => ACCOUNT_PATH, {
  notFound: () => "You have no such device.",
  error: () => "Something went wrong with opening this device.",
});
