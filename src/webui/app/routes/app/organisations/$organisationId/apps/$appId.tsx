import { Box, Chip, Typography } from "@mui/material";
import {
  isQuickEditOver,
  quickEditStatusName,
} from "@octopon/core/builder/sub/quick_edit/status";
import { GLOBAL_PROPERTIES } from "@octopon/core/config-server";
import { noErrorNoData } from "@octopon/core/infra/action-result";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { ConfirmDialog } from "@octopon/core/infra/component/confirm-dialog";
import {
  EntityCard,
  EntityLink,
} from "@octopon/core/infra/component/entity-card";
import { makeBranchErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { GlobalError } from "@octopon/core/infra/component/errors";
import {
  InlineTextRow,
  needsText,
} from "@octopon/core/infra/component/inline-text-row";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { NestedOutlet } from "@octopon/core/infra/component/layout/nested-outlet";
import { ReadOnlyField } from "@octopon/core/infra/component/read-only-field";
import {
  ActionSingle,
  SectionActions,
} from "@octopon/core/infra/component/section-actions";
import { SectionCard } from "@octopon/core/infra/component/section-card";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import {
  handleActionApiError,
  handleLoaderApiError,
} from "@octopon/core/infra/errors.server";
import {
  RefIdSchema,
  appFolder,
  appHistory,
  appPath,
  appQuickEdits,
  organisationHome,
} from "@octopon/core/infra/routes";
import { standardShouldRevalidate } from "@octopon/core/infra/section-filters";
import type { StrataHandle } from "@octopon/core/infra/strata/strata-handle";
import type { StrataLabelInput } from "@octopon/core/infra/strata/strata-label";
import { TopLevelInfoContext } from "@octopon/core/infra/top-level-context";
import {
  AppStatus,
  OctoponAgentBackend,
  OrganisationRole,
} from "@octopon/webapi-client";
import type { LoadAppResult, QuickEditSummary } from "@octopon/webapi-client";
import { useContext, useState } from "react";
import type { ActionFunctionArgs, LoaderFunctionArgs } from "react-router";
import {
  Form,
  redirect,
  useActionData,
  useLoaderData,
  useNavigation,
  useSubmit,
} from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

const ParamsSchema = z.object({
  organisationId: RefIdSchema,
  appId: RefIdSchema,
});

const AppFormSchema = z.union([
  // A row that saves itself.
  z.object({
    intent: z.literal("row"),
    row: z.literal("name"),
    name: z.string(),
  }),
  z.object({
    intent: z.literal("row"),
    row: z.literal("description"),
    description: z.string().trim(),
  }),
  z.object({ intent: z.enum(["finish", "archive", "restore", "remove"]) }),
]);

export const handle = {
  displayType: DisplayType.BRANCH,
  label: ({ loaderData }: StrataLabelInput) =>
    (loaderData as LoadAppResult | undefined)?.app.name ?? "App",
  strata: { size: "M" } satisfies StrataHandle,
};

export async function loader({ request, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId, appId } = ParamsSchema.parse(params);
    const [{ app }, { templates }] = await Promise.all([
      apiClient.useCase.loadApp({
        organisation_ref_id: organisationId,
        ref_id: appId,
      }),
      apiClient.useCase.findAppTemplates({}),
    ]);
    const hasAgent =
      GLOBAL_PROPERTIES.agentBackend !== OctoponAgentBackend.NOOP;
    const { quick_edits: quickEdits } = hasAgent
      ? await apiClient.useCase.findQuickEdits({
          organisation_ref_id: organisationId,
          app_ref_id: appId,
        })
      : { quick_edits: [] as QuickEditSummary[] };
    const template = templates.find((it) => it.name === app.template);
    return {
      organisationId,
      app,
      hasAgent,
      openQuickEdit:
        quickEdits.find(({ status }) => !isQuickEditOver(status)) ?? null,
      // What people know it by.
      templateTitle: template?.title ?? app.template,
    };
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export async function action({ request, params }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId, appId } = ParamsSchema.parse(params);
    const form = await parseForm(request, AppFormSchema);
    const about = { organisation_ref_id: organisationId, ref_id: appId };
    const apps = organisationHome(organisationId);

    switch (form.intent) {
      case "row":
        await apiClient.useCase.updateApp({
          ...about,
          name:
            form.row === "name"
              ? { should_change: true, value: form.name }
              : { should_change: false },
          description:
            form.row === "description"
              ? { should_change: true, value: form.description || null }
              : { should_change: false },
        });
        return noErrorNoData();

      case "finish":
        await apiClient.useCase.finishApp(about);
        return noErrorNoData();

      case "archive":
        await apiClient.useCase.archiveApp(about);
        return redirect(apps);

      case "restore":
        await apiClient.useCase.restoreApp(about);
        // Among the active ones, where it is now.
        return redirect(appPath(organisationId, appId));

      case "remove":
        await apiClient.useCase.removeApp(about);
        // The list stays as it was filtered, for who deletes several.
        return redirect(`${apps}${new URL(request.url).search}`);
    }
  } catch (error) {
    return handleActionApiError(error);
  }
}

export const shouldRevalidate = standardShouldRevalidate;

/** An app, which every member can change, and the places in it. */
export default function App() {
  const { organisationId, app, hasAgent, openQuickEdit, templateTitle } =
    useLoaderData<typeof loader>();
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const submit = useSubmit();
  const { organisation } = useContext(TopLevelInfoContext);
  const inputsEnabled = navigation.state === "idle";
  const [asksToDelete, setAsksToDelete] = useState(false);

  const isReady = app.status === AppStatus.READY;
  const amOwner = organisation?.role === OrganisationRole.OWNER;
  const apps = organisationHome(organisationId);
  const here = appPath(organisationId, app.ref_id);

  function menu() {
    if (!app.archived) {
      return [
        {
          id: "app-archive",
          label: "Archive",
          disabled: !inputsEnabled,
          onSelect: () => {
            void submit({ intent: "archive" }, { method: "post" });
          },
        },
      ];
    }
    return amOwner
      ? [
          {
            id: "app-remove",
            label: "Delete permanently…",
            danger: true,
            disabled: !inputsEnabled,
            onSelect: () => setAsksToDelete(true),
          },
        ]
      : [];
  }

  return (
    <EntityPanel
      kind="branch"
      key={app.ref_id}
      selectionFollowsPage={true}
      returnLocation={apps}
      inputsEnabled={inputsEnabled}
      menu={menu()}
    >
      <GlobalError actionResult={actionData} />

      <SectionCard
        title={app.name}
        actions={
          <SectionActions
            id="app"
            inputsEnabled={inputsEnabled}
            actions={[
              ...(app.archived
                ? [
                    ActionSingle({
                      text: "Restore",
                      value: "restore",
                      highlight: true,
                    }),
                  ]
                : []),
              ...(isReady
                ? []
                : [
                    ActionSingle({
                      text: "Try again",
                      value: "finish",
                      highlight: !app.archived,
                    }),
                  ]),
            ]}
          />
        }
      >
        {app.archived && (
          <Typography>
            This app is archived. To change it, restore it first.
          </Typography>
        )}
        {!isReady && (
          <Typography>
            This app is not ready. Its files are still being made, or that went
            wrong. You can try again, and we also do so by ourselves, every
            hour.
          </Typography>
        )}

        <InlineTextRow
          action={here}
          row="name"
          field="name"
          label="Name"
          saved={app.name}
          inputsEnabled={inputsEnabled && !app.archived}
          validate={needsText("An app needs a name")}
          maxLength={100}
        />
        <InlineTextRow
          action={here}
          row="description"
          field="description"
          label="Description"
          saved={app.description ?? ""}
          inputsEnabled={inputsEnabled && !app.archived}
          multiline
          maxLength={2000}
        />
        {/* Its label is on its border, and those above are over theirs. */}
        <Box sx={{ pt: 1 }}>
          <ReadOnlyField
            id="template"
            label="Made from"
            value={`${templateTitle}, version ${app.template_version}`}
          />
        </Box>
      </SectionCard>

      {isReady && (
        <div>
          {hasAgent ? (
            <EntityCard entityId="app-quick-edits">
              <EntityLink to={appQuickEdits(organisationId, app.ref_id)}>
                Quick edits
                {openQuickEdit !== null && (
                  <Chip
                    size="small"
                    label={quickEditStatusName(openQuickEdit.status)}
                    sx={{ marginLeft: "auto" }}
                  />
                )}
              </EntityLink>
            </EntityCard>
          ) : (
            <Typography sx={{ px: "12px", pb: 1 }}>
              There is no agent here to change this app with.
            </Typography>
          )}
          <EntityCard entityId="app-files">
            <EntityLink to={appFolder(organisationId, app.ref_id, "")}>
              Files
            </EntityLink>
          </EntityCard>
          <EntityCard entityId="app-history">
            <EntityLink to={appHistory(organisationId, app.ref_id)}>
              History
            </EntityLink>
          </EntityCard>
        </div>
      )}

      <Form method="post">
        <ConfirmDialog
          open={asksToDelete}
          onClose={() => setAsksToDelete(false)}
          title={`Delete ${app.name}?`}
          confirm="Delete"
          intent="remove"
          typeFirst={app.name}
        >
          It is then gone for good, for everybody in the organisation.
        </ConfirmDialog>
      </Form>

      <NestedOutlet />
    </EntityPanel>
  );
}

export const ErrorBoundary = makeBranchErrorBoundary(
  ({ organisationId }) => organisationHome(organisationId as string),
  {
    notFound: () => "There is no such app. It may have been deleted.",
    error: () => "Something went wrong with opening the app.",
  },
);
