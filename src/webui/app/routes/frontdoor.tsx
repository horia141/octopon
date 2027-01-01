import { saveFrontDoorInfo } from "@octopon/core/frontdoor.server";
import type { LoaderFunctionArgs } from "react-router";
import { redirect } from "react-router";

import { SERVICE_PROPERTIES } from "~/logic/config.server";

/**
 * Where the desktop and mobile apps come in, each time they start. They say in the
 * address what they are, which is kept for as long as they are open.
 */
export async function loader({ url }: LoaderFunctionArgs) {
  const cookie = await saveFrontDoorInfo(
    url.searchParams,
    SERVICE_PROPERTIES.sessionCookieSecure,
  );
  return redirect("/app", cookie ? { headers: { "Set-Cookie": cookie } } : {});
}
