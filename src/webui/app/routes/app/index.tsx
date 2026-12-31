import { Typography } from "@mui/material";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { makeTrunkErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import {
  NavSingle,
  SectionActions,
} from "@octopon/core/infra/component/section-actions";
import {
  ActionsPosition,
  SectionCard,
} from "@octopon/core/infra/component/section-card";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import { handleLoaderApiError } from "@octopon/core/infra/errors.server";
import { organisationHome } from "@octopon/core/infra/routes";
import type { StrataHandle } from "@octopon/core/infra/strata/strata-handle";
import { organisationToOpen } from "@octopon/core/users/sub/organisation/current-organisation";
import { loadLastOrganisation } from "@octopon/core/users/sub/organisation/last-organisation.server";
import type { LoaderFunctionArgs } from "react-router";
import { redirect } from "react-router";

export const handle = {
  displayType: DisplayType.TRUNK,
  label: "Start",
  strata: { size: "M" } satisfies StrataHandle,
};

export async function loader({ request }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { entries } = await apiClient.useCase.findOrganisations({});
    const organisation = organisationToOpen(
      entries.map((entry) => entry.organisation),
      await loadLastOrganisation(request.headers.get("Cookie")),
    );
    return organisation === null
      ? null
      : redirect(organisationHome(organisation.ref_id));
  } catch (error) {
    handleLoaderApiError(error);
  }
}

/** Where somebody starts who is not in an organisation. */
export default function Start() {
  return (
    <EntityPanel kind="trunk" title="Start">
      <SectionCard
        title="Create an organisation"
        actionsPosition={ActionsPosition.BELOW}
        actions={
          <SectionActions
            id="start"
            inputsEnabled={true}
            actions={[
              NavSingle({
                text: "Create an organisation",
                link: "/app/organisations/new",
                highlight: true,
              }),
            ]}
          />
        }
      >
        <Typography>
          Apps belong to an organisation, and you are not in one yet. It can be
          a company, a team or only you.
        </Typography>
      </SectionCard>

      <SectionCard title="Join one" lends={false}>
        <Typography>
          An owner of an organisation can invite you. Open the link that they
          send you.
        </Typography>
      </SectionCard>
    </EntityPanel>
  );
}

export const ErrorBoundary = makeTrunkErrorBoundary("Start", {
  error: () => "Something went wrong with finding your organisations.",
});
