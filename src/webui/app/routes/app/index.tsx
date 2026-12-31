import { Typography } from "@mui/material";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { SectionCard } from "@octopon/core/infra/component/section-card";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import type { StrataHandle } from "@octopon/core/infra/strata/strata-handle";

export const handle = {
  displayType: DisplayType.TRUNK,
  label: "Start",
  strata: { size: "M" } satisfies StrataHandle,
};

/** Where somebody starts who is not in an organisation. */
export default function Start() {
  return (
    <EntityPanel kind="trunk" title="Start">
      <SectionCard title="No organisation yet">
        <Typography>
          Apps belong to an organisation, and you are not in one yet.
        </Typography>
        <Typography color="textSecondary">
          Creating an organisation, and joining one with an invite, are not
          there yet either. They come next.
        </Typography>
      </SectionCard>
    </EntityPanel>
  );
}
