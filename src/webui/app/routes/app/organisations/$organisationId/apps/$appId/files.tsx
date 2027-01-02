import FolderIcon from "@mui/icons-material/Folder";
import FileIcon from "@mui/icons-material/InsertDriveFileOutlined";
import { Typography } from "@mui/material";
import { FolderPath } from "@octopon/core/apps/sub/source/component/folder-path";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import {
  EntityCard,
  EntityLink,
} from "@octopon/core/infra/component/entity-card";
import { makeLeafErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { NestedOutlet } from "@octopon/core/infra/component/layout/nested-outlet";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import { handleLoaderApiError } from "@octopon/core/infra/errors.server";
import {
  RefIdSchema,
  appFile,
  appFolder,
  appPath,
  extractFolderFromPath,
} from "@octopon/core/infra/routes";
import { standardShouldRevalidate } from "@octopon/core/infra/section-filters";
import type { StrataHandle } from "@octopon/core/infra/strata/strata-handle";
import type {
  LoaderFunctionArgs,
  ShouldRevalidateFunctionArgs,
} from "react-router";
import { useLoaderData } from "react-router";
import { z } from "zod";

const ParamsSchema = z.object({
  organisationId: RefIdSchema,
  appId: RefIdSchema,
});

export const handle = {
  displayType: DisplayType.LEAF,
  label: "Files",
  strata: { size: "M" } satisfies StrataHandle,
};

export async function loader({ request, url, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId, appId } = ParamsSchema.parse(params);
    const folder = extractFolderFromPath(url.pathname);
    const { entries } = await apiClient.useCase.findAppFiles({
      organisation_ref_id: organisationId,
      app_ref_id: appId,
      folder,
    });
    return { organisationId, appId, folder, entries };
  } catch (error) {
    handleLoaderApiError(error);
  }
}

/** Another folder is another list, and a file in the same one is not. */
export function shouldRevalidate(args: ShouldRevalidateFunctionArgs) {
  return (
    extractFolderFromPath(args.currentUrl.pathname) !==
      extractFolderFromPath(args.nextUrl.pathname) ||
    standardShouldRevalidate(args)
  );
}

/** What is in a folder of an app. Another folder opens in here, and a file beside it. */
export default function AppFiles() {
  const { organisationId, appId, folder, entries } =
    useLoaderData<typeof loader>();

  return (
    <EntityPanel
      kind="leaf"
      key={folder}
      fakeKey={`apps/${appId}/files/${folder}`}
      showPosition={false}
      selectionFollowsPage={true}
      returnLocation={appPath(organisationId, appId)}
      inputsEnabled={true}
    >
      {folder !== "" && (
        <FolderPath
          organisationId={organisationId}
          appId={appId}
          folder={folder}
        />
      )}

      {entries.length === 0 && (
        <Typography sx={{ px: "0.75rem" }}>
          There are no files here yet.
        </Typography>
      )}

      <div>
        {entries.map(({ path, is_folder: isFolder }) => (
          <EntityCard key={path}>
            <EntityLink
              to={(isFolder ? appFolder : appFile)(organisationId, appId, path)}
            >
              {isFolder ? (
                <FolderIcon fontSize="small" titleAccess="Folder" />
              ) : (
                <FileIcon fontSize="small" titleAccess="File" />
              )}
              <span>{path.split("/").at(-1)}</span>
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
    notFound: () => "There is no such folder. It may have been moved.",
    error: () => "Something went wrong with opening the folder.",
  },
);
