import { Chip, Typography } from "@mui/material";
import {
  isQuickEditOver,
  quickEditStatusName,
} from "@octopon/core/builder/sub/quick_edit/status";
import { momentOf } from "@octopon/core/common/timestamp";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import {
  EntityCard,
  EntityLink,
} from "@octopon/core/infra/component/entity-card";
import { makeLeafErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { NestedOutlet } from "@octopon/core/infra/component/layout/nested-outlet";
import {
  NavSingle,
  SectionActions,
} from "@octopon/core/infra/component/section-actions";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import { handleLoaderApiError } from "@octopon/core/infra/errors.server";
import {
  RefIdSchema,
  appPath,
  appQuickEdits,
} from "@octopon/core/infra/routes";
import { standardShouldRevalidate } from "@octopon/core/infra/section-filters";
import type { StrataHandle } from "@octopon/core/infra/strata/strata-handle";
import { TopLevelInfoContext } from "@octopon/core/infra/top-level-context";
import { useContext } from "react";
import type { LoaderFunctionArgs } from "react-router";
import { useLoaderData } from "react-router";
import { z } from "zod";

const ParamsSchema = z.object({
  organisationId: RefIdSchema,
  appId: RefIdSchema,
});

export const handle = {
  displayType: DisplayType.LEAF,
  label: "Quick edits",
  strata: { size: "M" } satisfies StrataHandle,
};

export async function loader({ request, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId, appId } = ParamsSchema.parse(params);
    const [{ app }, { quick_edits: quickEdits }] = await Promise.all([
      apiClient.useCase.loadApp({
        organisation_ref_id: organisationId,
        ref_id: appId,
      }),
      apiClient.useCase.findQuickEdits({
        organisation_ref_id: organisationId,
        app_ref_id: appId,
      }),
    ]);
    return { organisationId, app, quickEdits };
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export const shouldRevalidate = standardShouldRevalidate;

/** The quick edits of an app: the open one, and then those that are over, the newest first. */
export default function QuickEdits() {
  const { organisationId, app, quickEdits } = useLoaderData<typeof loader>();
  const { user } = useContext(TopLevelInfoContext);
  const here = appQuickEdits(organisationId, app.ref_id);
  const hasOpenOne = quickEdits.some(({ status }) => !isQuickEditOver(status));
  const canStart = !app.archived && !hasOpenOne;

  return (
    <EntityPanel
      kind="leaf"
      key={app.ref_id}
      fakeKey={`apps/${app.ref_id}/quick-edits`}
      showPosition={false}
      selectionFollowsPage={true}
      returnLocation={appPath(organisationId, app.ref_id)}
      inputsEnabled={true}
      actions={
        canStart ? (
          <SectionActions
            id="quick-edits"
            inputsEnabled={true}
            actions={[NavSingle({ text: "New", link: `${here}/new` })]}
          />
        ) : undefined
      }
    >
      {quickEdits.length === 0 && (
        <Typography sx={{ px: "0.75rem" }}>
          {canStart
            ? "Nothing was changed here with an agent yet. Say what should change with New."
            : "Nothing was changed here with an agent."}
        </Typography>
      )}

      <div>
        {quickEdits.map((quickEdit) => (
          <EntityCard key={quickEdit.ref_id}>
            <EntityLink
              to={appQuickEdits(organisationId, app.ref_id, quickEdit.ref_id)}
            >
              <span style={{ minWidth: 0 }}>
                <Typography
                  component="span"
                  noWrap
                  sx={{ display: "block", fontSize: "inherit" }}
                >
                  {quickEdit.wish}
                </Typography>
                <Typography
                  component="span"
                  variant="caption"
                  sx={{ display: "block" }}
                >
                  {quickEdit.started_by},{" "}
                  {momentOf(quickEdit.created_time, user.timezone)}
                </Typography>
              </span>
              <Chip
                size="small"
                label={quickEditStatusName(quickEdit.status)}
                variant={
                  isQuickEditOver(quickEdit.status) ? "outlined" : "filled"
                }
                sx={{ marginLeft: "auto" }}
              />
            </EntityLink>
          </EntityCard>
        ))}
      </div>

      <NestedOutlet />
    </EntityPanel>
  );
}

export const ErrorBoundary = makeLeafErrorBoundary(
  ({ organisationId, appId }) =>
    appPath(organisationId as string, appId as string),
  {
    notFound: () => "There is no such app, or it has no quick edits.",
    error: () => "Something went wrong with opening the quick edits.",
  },
);
