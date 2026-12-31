import { Typography } from "@mui/material";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import type { StrataHandle } from "@octopon/core/infra/strata/strata-handle";

export const handle = {
  displayType: DisplayType.TRUNK,
  label: "Apps",
  strata: { size: "M" } satisfies StrataHandle,
};

/** The apps of an organisation. */
export default function Apps() {
  return (
    <EntityPanel kind="trunk">
      <Typography sx={{ px: "0.75rem" }}>
        There are no apps here yet. Creating one comes in a later version.
      </Typography>
    </EntityPanel>
  );
}
