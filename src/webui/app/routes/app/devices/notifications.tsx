import { aGlobalError, noErrorNoData } from "@octopon/core/infra/action-result";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { handleActionApiError } from "@octopon/core/infra/errors.server";
import {
  loadDeviceCookie,
  saveDeviceCookie,
} from "@octopon/core/users/sub/device/device-cookie.server";
import type { ActionFunctionArgs } from "react-router";
import { data } from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

import { SERVICE_PROPERTIES } from "~/logic/config.server";

const FormSchema = z.object({
  // Reconnecting is the page's own doing, and turns nothing on.
  intent: z.enum(["turn-on", "reconnect"]),
  pushAddress: z.string(),
  // What to tell the address by later (`pushAddressMark`).
  mark: z.string(),
});

/** Says where the device that the page is open on gets its notifications. */
export async function action({ request }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);
  const form = await parseForm(request, FormSchema);
  const cookie = await loadDeviceCookie(request);
  if (cookie.id === undefined) {
    return aGlobalError("Load the page again on this device, and then retry");
  }

  try {
    const args = { device_id: cookie.id, push_address: form.pushAddress };
    if (form.intent === "turn-on") {
      await apiClient.useCase.turnOnNotifications(args);
    } else {
      await apiClient.useCase.reconnectNotifications(args);
    }
    return data(noErrorNoData(), {
      headers: {
        "Set-Cookie": await saveDeviceCookie(
          { ...cookie, pushed: form.mark },
          SERVICE_PROPERTIES.sessionCookieSecure,
        ),
      },
    });
  } catch (error) {
    if (form.intent === "reconnect") {
      // Nobody asked for it, and it is tried again when a page next opens.
      console.error("Could not reconnect the device", error);
      return noErrorNoData();
    }
    return handleActionApiError(error);
  }
}
