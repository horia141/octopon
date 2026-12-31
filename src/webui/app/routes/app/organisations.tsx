import { Chip, Typography } from "@mui/material";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import {
  EntityCard,
  EntityLink,
} from "@octopon/core/infra/component/entity-card";
import { makeTrunkErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { NestedOutlet } from "@octopon/core/infra/component/layout/nested-outlet";
import {
  NavSingle,
  SectionActions,
} from "@octopon/core/infra/component/section-actions";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import { handleLoaderApiError } from "@octopon/core/infra/errors.server";
import { organisationHome } from "@octopon/core/infra/routes";
import type { StrataHandle } from "@octopon/core/infra/strata/strata-handle";
import { organisationRoleName } from "@octopon/core/users/sub/organisation/sub/membership/role-name";
import type { LoaderFunctionArgs } from "react-router";
import { useLoaderData } from "react-router";

export const handle = {
  displayType: DisplayType.TRUNK,
  label: "Organisations",
  strata: { size: "M" } satisfies StrataHandle,
};

export async function loader({ request }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    return await apiClient.useCase.findOrganisations({});
  } catch (error) {
    handleLoaderApiError(error);
  }
}

/** The organisations that somebody is in. */
export default function Organisations() {
  const { entries } = useLoaderData<typeof loader>();

  return (
    <EntityPanel
      kind="trunk"
      title="Organisations"
      count={entries.length}
      actions={
        <SectionActions
          id="organisations"
          inputsEnabled={true}
          actions={[NavSingle({ text: "New", link: "/app/organisations/new" })]}
        />
      }
    >
      {entries.length === 0 ? (
        <Typography sx={{ px: "0.75rem" }}>
          You are not in an organisation yet.
        </Typography>
      ) : (
        <div>
          {entries.map(({ organisation, role }) => (
            <EntityCard
              key={organisation.ref_id}
              entityId={`organisation-${organisation.ref_id}`}
            >
              <EntityLink to={organisationHome(organisation.ref_id)}>
                {organisation.name}
                <Chip
                  size="small"
                  label={organisationRoleName(role)}
                  sx={{ marginLeft: "auto" }}
                />
              </EntityLink>
            </EntityCard>
          ))}
        </div>
      )}

      <NestedOutlet />
    </EntityPanel>
  );
}

export const ErrorBoundary = makeTrunkErrorBoundary("Organisations", {
  error: () => "Something went wrong with finding your organisations.",
});
