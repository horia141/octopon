import { useState } from "react";

import { extractOrganisationFromPath } from "#/core/infra/routes";
import type { OwnOrganisation } from "#/core/infra/top-level-context";

/**
 * The organisation to show to somebody who did not say which: the one that they
 * used last, while they are in it, or else the first. None if they are in none.
 */
export function organisationToOpen<O extends Pick<OwnOrganisation, "ref_id">>(
  organisations: readonly O[],
  lastRefId: string | null,
): O | null {
  return (
    organisations.find((it) => it.ref_id === lastRefId) ??
    organisations.at(0) ??
    null
  );
}

/**
 * The organisation that the page at this address is in. A page that is in none,
 * such as the list of all of them, keeps the one that was open before it.
 */
export function useCurrentOrganisation(
  organisations: readonly OwnOrganisation[],
  path: string,
  savedLastRefId: string | null,
): OwnOrganisation | null {
  const [lastRefId, setLastRefId] = useState(savedLastRefId);
  const refIdHere = extractOrganisationFromPath(path);
  const here = organisations.find((it) => it.ref_id === refIdHere);

  if (here !== undefined && here.ref_id !== lastRefId) {
    setLastRefId(here.ref_id);
  }

  return here ?? organisationToOpen(organisations, lastRefId);
}
