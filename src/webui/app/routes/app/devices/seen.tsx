import { noErrorNoData } from "@octopon/core/infra/action-result";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { registerDevice } from "@octopon/core/users/sub/device/register-device.server";
import type { ActionFunctionArgs } from "react-router";
import { data } from "react-router";

import { SERVICE_PROPERTIES } from "~/logic/config.server";

/** Notes that the device is used today, for a page that stays open (`DeviceSeenKeeper`). */
export async function action({ request }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);
  const { user } = await apiClient.useCase.loadUser({});
  const deviceCookie = await registerDevice(
    request,
    apiClient,
    user,
    SERVICE_PROPERTIES.sessionCookieSecure,
  );

  return data(
    noErrorNoData(),
    deviceCookie ? { headers: { "Set-Cookie": deviceCookie } } : undefined,
  );
}
