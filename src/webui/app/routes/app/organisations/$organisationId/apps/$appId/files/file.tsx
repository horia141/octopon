import { Typography } from "@mui/material";
import { FileText } from "@octopon/core/apps/sub/source/component/file-text";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { makeLeafletErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import { handleLoaderApiError } from "@octopon/core/infra/errors.server";
import {
  RefIdSchema,
  appFolder,
  extractFileFromPath,
  folderOf,
} from "@octopon/core/infra/routes";
import { standardShouldRevalidate } from "@octopon/core/infra/section-filters";
import type { StrataHandle } from "@octopon/core/infra/strata/strata-handle";
import type { StrataLabelInput } from "@octopon/core/infra/strata/strata-label";
import { SourceContent } from "@octopon/webapi-client";
import type { LoadAppFileResult, SourceFile } from "@octopon/webapi-client";
import type { LoaderFunctionArgs } from "react-router";
import { useLoaderData } from "react-router";
import { z } from "zod";

const ParamsSchema = z.object({
  organisationId: RefIdSchema,
  appId: RefIdSchema,
});

export const handle = {
  displayType: DisplayType.LEAFLET,
  label: ({ loaderData }: StrataLabelInput) =>
    (loaderData as LoadAppFileResult | undefined)?.file.path
      .split("/")
      .at(-1) ?? "File",
  strata: { size: "B", grow: true } satisfies StrataHandle,
};

export async function loader({ request, url, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId, appId } = ParamsSchema.parse(params);
    const { file } = await apiClient.useCase.loadAppFile({
      organisation_ref_id: organisationId,
      app_ref_id: appId,
      path: extractFileFromPath(url.pathname),
    });
    return { organisationId, appId, file };
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export const shouldRevalidate = standardShouldRevalidate;

/** A file of an app, as it is now. */
export default function AppFile() {
  const { organisationId, appId, file } = useLoaderData<typeof loader>();

  return (
    <EntityPanel
      kind="leaflet"
      key={file.path}
      fakeKey={`apps/${appId}/file/${file.path}`}
      showPosition={false}
      returnLocation={appFolder(organisationId, appId, folderOf(file.path))}
      inputsEnabled={true}
    >
      <FileContent file={file} />
    </EntityPanel>
  );
}

function FileContent({ file }: { file: SourceFile }) {
  switch (file.content) {
    case SourceContent.TEXT:
      return file.text === "" ? (
        <Typography>This file is empty.</Typography>
      ) : (
        <FileText text={file.text} />
      );
    case SourceContent.NOT_TEXT:
      return <Typography>This file is not text, such as an image.</Typography>;
    case SourceContent.TOO_LONG:
      return <Typography>This file is too long to show here.</Typography>;
  }
}

export const ErrorBoundary = makeLeafletErrorBoundary(
  (params) =>
    appFolder(
      params.organisationId as string,
      params.appId as string,
      folderOf(params["*"] ?? ""),
    ),
  {
    notFound: () => "There is no such file. It may have been moved.",
    error: () => "Something went wrong with opening the file.",
  },
);
