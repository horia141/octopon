import { Box } from "@mui/material";
import type { PropsWithChildren } from "react";
import { Link } from "react-router";

import { strataColors } from "#/core/infra/component/strata-tokens";
import { useSectionFiltersPreservedTo } from "#/core/infra/component/use-section-filter";

interface EntityCardProps {
  entityId?: string;
}

/** A row of a list. What it shows goes in an `EntityLink`, which opens it. */
export function EntityCard(props: PropsWithChildren<EntityCardProps>) {
  return (
    <Box
      id={props.entityId}
      // An item of a list: `e` goes into the list, and then `j` and `k` move
      // between the items and `↵` opens one.
      data-strata-item=""
      tabIndex={-1}
      sx={{
        // The one with the keyboard focus is marked by a line on its left. The
        // one that `j` and `k` were last on keeps it (`data-strata-remembered`)
        // while the keyboard is elsewhere, in the column that shows it open.
        "&:focus, &[data-strata-remembered]": {
          outline: "none",
          boxShadow: `inset 2px 0 0 ${strataColors.amber}`,
        },
        borderBottom: `1px solid ${strataColors.line}`,
        "&:hover": { backgroundColor: "action.hover" },
      }}
    >
      {props.children}
    </Box>
  );
}

interface EntityLinkProps {
  to: string;
}

/** What opens the item of a row, all across it. */
export function EntityLink(props: PropsWithChildren<EntityLinkProps>) {
  // Opening an item from a filtered list keeps the list filtered.
  const to = useSectionFiltersPreservedTo(props.to);

  return (
    <Box
      component={Link}
      to={to}
      // The focus stays with the row, and does not go to the link in it.
      onMouseDown={(event: React.MouseEvent) => event.preventDefault()}
      sx={{
        display: "flex",
        alignItems: "center",
        gap: "0.5rem",
        padding: "10px 12px",
        color: "text.primary",
        textDecoration: "none",
        overflowWrap: "anywhere",
      }}
    >
      {props.children}
    </Box>
  );
}
