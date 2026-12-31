import { AppShell } from "@octopon/webapi-client";
import { useContext } from "react";

import { StrataColumnsContext } from "#/core/infra/component/layout/strata-columns-context";
import { FrontDoorInfoContext } from "#/core/infra/frontdoor-info-context";

/**
 * Whether the places the keys lead to may be opened in a tab of their own
 * (`⇧` with the last letter of a label): in a browser on a computer, which has
 * tabs. A phone has none to open.
 */
export function useStrataNewTab(): boolean {
  const frontDoor = useContext(FrontDoorInfoContext);
  const columns = useContext(StrataColumnsContext);
  return frontDoor.appShell === AppShell.BROWSER && columns?.phone !== true;
}
