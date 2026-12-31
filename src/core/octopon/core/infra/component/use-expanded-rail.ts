import { useCallback, useState } from "react";

import { EXPANDED_RAIL_COOKIE_NAME } from "#/core/infra/names";

const ONE_YEAR_S = 365 * 24 * 60 * 60;

/**
 * Whether the menu on the left was left wide in this browser. It is in a cookie,
 * so that the server draws the page as it is going to be.
 */
export function readExpandedRail(cookieHeader: string | null): boolean {
  return (cookieHeader ?? "")
    .split(";")
    .some((cookie) => cookie.trim() === `${EXPANDED_RAIL_COOKIE_NAME}=true`);
}

/** Whether the menu on the left is wide, and what makes it so or not. */
export function useExpandedRail(saved: boolean): [boolean, () => void] {
  const [expanded, setExpanded] = useState(saved);

  const toggle = useCallback(() => {
    const next = !expanded;
    setExpanded(next);
    document.cookie = `${EXPANDED_RAIL_COOKIE_NAME}=${next}; path=/; max-age=${ONE_YEAR_S}; samesite=lax`;
  }, [expanded]);

  return [expanded, toggle];
}
