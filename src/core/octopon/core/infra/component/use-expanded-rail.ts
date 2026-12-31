import { useCallback } from "react";
import { useFetcher, useRouteLoaderData } from "react-router";

import { ACCOUNT_PATH } from "#/core/infra/routes";

/**
 * Whether the menu on the left is wide, and what makes it so or not. It is one
 * of the settings of the user, which the root of the site loads, and the page of
 * their account changes. The menu does not wait for that.
 */
export function useExpandedRail(): [boolean, () => void] {
  const rootData = useRouteLoaderData("root") as
    { useExpandedRail?: boolean } | undefined;
  const fetcher = useFetcher();
  const asked = fetcher.formData?.get("useExpandedRail");
  const expanded =
    asked === undefined
      ? (rootData?.useExpandedRail ?? false)
      : asked === "true";

  const toggle = useCallback(() => {
    void fetcher.submit(
      {
        intent: "row",
        row: "expanded-rail",
        useExpandedRail: String(!expanded),
      },
      { method: "post", action: ACCOUNT_PATH },
    );
  }, [expanded, fetcher]);

  return [expanded, toggle];
}
