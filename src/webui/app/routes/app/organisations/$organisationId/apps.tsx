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
  FilterFewOptionsCompact,
  NavSingle,
  SectionActions,
} from "@octopon/core/infra/component/section-actions";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import { useSectionFilters } from "@octopon/core/infra/component/use-section-filter";
import { handleLoaderApiError } from "@octopon/core/infra/errors.server";
import { RefIdSchema, organisationHome } from "@octopon/core/infra/routes";
import { standardShouldRevalidate } from "@octopon/core/infra/section-filters";
import type { StrataHandle } from "@octopon/core/infra/strata/strata-handle";
import { AppStatus } from "@octopon/webapi-client";
import type { LoaderFunctionArgs } from "react-router";
import { useLoaderData } from "react-router";
import { z } from "zod";

const ParamsSchema = z.object({ organisationId: RefIdSchema });

const FILTERS = z.object({
  show: z.enum(["active", "archived"]).default("active"),
});

export const handle = {
  displayType: DisplayType.TRUNK,
  label: "Apps",
  strata: { size: "M" } satisfies StrataHandle,
};

export async function loader({ request, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId } = ParamsSchema.parse(params);
    // All of them, as the filter only changes what is shown of them.
    const { apps } = await apiClient.useCase.findApps({
      organisation_ref_id: organisationId,
      allow_archived: true,
    });
    return { organisationId, apps };
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export const shouldRevalidate = standardShouldRevalidate;

/** The apps of an organisation. */
export default function Apps() {
  const { organisationId, apps } = useLoaderData<typeof loader>();
  const [{ show }, setFilters] = useSectionFilters("apps", FILTERS);
  const here = organisationHome(organisationId);
  const shown = apps.filter((app) => app.archived === (show === "archived"));

  return (
    <EntityPanel
      kind="trunk"
      count={shown.length}
      actions={
        <SectionActions
          id="apps"
          inputsEnabled={true}
          actions={[
            NavSingle({ text: "New", link: `${here}/new` }),
            FilterFewOptionsCompact<z.infer<typeof FILTERS>["show"]>(
              "Show",
              show,
              [
                { value: "active", text: "Active" },
                { value: "archived", text: "Archived" },
              ],
              (selected) => setFilters({ show: selected }),
            ),
          ]}
        />
      }
    >
      {shown.length === 0 && (
        <Typography sx={{ px: "0.75rem" }}>
          {apps.length === 0
            ? "There are no apps here yet. Create one with New."
            : show === "archived"
              ? "No app is archived."
              : "All the apps here are archived."}
        </Typography>
      )}

      <div>
        {shown.map((app) => (
          <EntityCard key={app.ref_id} entityId={`app-${app.ref_id}`}>
            <EntityLink to={`${here}/${app.ref_id}`}>
              <span>{app.name}</span>
              {app.description && (
                <Typography
                  noWrap
                  variant="body2"
                  sx={{ color: "text.secondary", flex: 1, minWidth: 0 }}
                >
                  {app.description}
                </Typography>
              )}
              {app.status === AppStatus.CREATING && (
                <Chip
                  size="small"
                  label="Not ready"
                  sx={{ marginLeft: "auto" }}
                />
              )}
            </EntityLink>
          </EntityCard>
        ))}
      </div>

      <NestedOutlet />
    </EntityPanel>
  );
}

export const ErrorBoundary = makeTrunkErrorBoundary("Apps", {
  error: () => "Something went wrong with finding the apps.",
});
