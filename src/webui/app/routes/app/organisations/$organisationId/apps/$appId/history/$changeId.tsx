import { Stack, Typography } from "@mui/material";
import { FileDiff } from "@octopon/core/apps/sub/source/component/file-diff";
import { momentOf } from "@octopon/core/common/timestamp";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { makeLeafletErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import { handleLoaderApiError } from "@octopon/core/infra/errors.server";
import { RefIdSchema, appHistory } from "@octopon/core/infra/routes";
import { standardShouldRevalidate } from "@octopon/core/infra/section-filters";
import type { StrataHandle } from "@octopon/core/infra/strata/strata-handle";
import type { StrataLabelInput } from "@octopon/core/infra/strata/strata-label";
import { TopLevelInfoContext } from "@octopon/core/infra/top-level-context";
import type { LoadAppChangeResult } from "@octopon/webapi-client";
import { useContext } from "react";
import type { LoaderFunctionArgs } from "react-router";
import { useLoaderData } from "react-router";
import { z } from "zod";

const ParamsSchema = z.object({
  organisationId: RefIdSchema,
  appId: RefIdSchema,
  changeId: z.string().regex(/^[0-9a-f]{40}$/),
});

export const handle = {
  displayType: DisplayType.LEAFLET,
  label: ({ loaderData }: StrataLabelInput) =>
    (loaderData as LoadAppChangeResult | undefined)?.diff.change.title ??
    "Change",
  strata: { size: "B", grow: true } satisfies StrataHandle,
};

export async function loader({ request, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId, appId, changeId } = ParamsSchema.parse(params);
    const { diff } = await apiClient.useCase.loadAppChange({
      organisation_ref_id: organisationId,
      app_ref_id: appId,
      change_id: changeId,
    });
    return { organisationId, appId, diff };
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export const shouldRevalidate = standardShouldRevalidate;

/** A change to an app: why, and what it did to each file. */
export default function AppChange() {
  const {
    organisationId,
    appId,
    diff: { change, files },
  } = useLoaderData<typeof loader>();
  const { user } = useContext(TopLevelInfoContext);

  return (
    <EntityPanel
      kind="leaflet"
      key={change.id}
      fakeKey={`apps/${appId}/history/${change.id}`}
      returnLocation={appHistory(organisationId, appId)}
      inputsEnabled={true}
    >
      <Stack spacing={1}>
        <Typography component="h2" variant="h6">
          {change.title}
        </Typography>
        <Typography variant="caption">
          {change.author}, {momentOf(change.made_at, user.timezone)}
        </Typography>
        {change.text !== "" && (
          <Typography sx={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>
            {change.text}
          </Typography>
        )}
        {files.length === 0 && (
          <Typography>It changed nothing in the files.</Typography>
        )}
        {files.map((file) => (
          <FileDiff key={file.path} file={file} />
        ))}
      </Stack>
    </EntityPanel>
  );
}

export const ErrorBoundary = makeLeafletErrorBoundary(
  ({ organisationId, appId }) =>
    appHistory(organisationId as string, appId as string),
  {
    notFound: () => "There is no such change.",
    error: () => "Something went wrong with opening the change.",
  },
);
