import {
  EntityCard,
  EntityLink,
} from "@octopon/core/infra/component/entity-card";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { NestedOutlet } from "@octopon/core/infra/component/layout/nested-outlet";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import {
  organisationMembers,
  organisationProperties,
} from "@octopon/core/infra/routes";
import type { StrataHandle } from "@octopon/core/infra/strata/strata-handle";
import { useParams } from "react-router";

export const handle = {
  displayType: DisplayType.TRUNK,
  label: "Organisation",
  strata: { size: "S" } satisfies StrataHandle,
};

/** The places about the organisation itself, each of which opens beside it. */
export default function OrganisationAbout() {
  // The page around this one has checked that there is such an organisation.
  const organisationId = useParams().organisationId as string;

  return (
    <EntityPanel kind="trunk" selectionFollowsPage={true}>
      <div>
        <EntityCard entityId="organisation-properties">
          <EntityLink to={organisationProperties(organisationId)}>
            Properties
          </EntityLink>
        </EntityCard>
        <EntityCard entityId="organisation-members">
          <EntityLink to={organisationMembers(organisationId)}>
            Members
          </EntityLink>
        </EntityCard>
      </div>

      <NestedOutlet />
    </EntityPanel>
  );
}
