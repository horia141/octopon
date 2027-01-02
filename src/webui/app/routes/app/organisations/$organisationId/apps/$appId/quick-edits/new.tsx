import { FormControl, InputLabel, OutlinedInput } from "@mui/material";
import { isQuickEditOver } from "@octopon/core/builder/sub/quick_edit/status";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { makeLeafletErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { FieldError, GlobalError } from "@octopon/core/infra/component/errors";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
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
import { RefIdSchema, appQuickEdits } from "@octopon/core/infra/routes";
import type { StrataHandle } from "@octopon/core/infra/strata/strata-handle";
import type { ApiClient } from "@octopon/webapi-client";
import type { ActionFunctionArgs, LoaderFunctionArgs } from "react-router";
import {
  redirect,
  useActionData,
  useNavigation,
  useParams,
} from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

const ParamsSchema = z.object({
  organisationId: RefIdSchema,
  appId: RefIdSchema,
});

const StartFormSchema = z.object({ wish: z.string() });

export const handle = {
  displayType: DisplayType.LEAFLET,
  label: "New quick edit",
  strata: { size: "B", grow: true } satisfies StrataHandle,
};

/** The address of the open one of an app, if there is one. */
async function openOne(
  apiClient: ApiClient,
  organisationId: string,
  appId: string,
): Promise<string | null> {
  const { quick_edits: quickEdits } = await apiClient.useCase.findQuickEdits({
    organisation_ref_id: organisationId,
    app_ref_id: appId,
  });
  const open = quickEdits.find(({ status }) => !isQuickEditOver(status));
  return open === undefined
    ? null
    : appQuickEdits(organisationId, appId, open.ref_id);
}

export async function loader({ request, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId, appId } = ParamsSchema.parse(params);
    // There can only be one, so who wants another one is shown that.
    const open = await openOne(apiClient, organisationId, appId);
    return open === null ? null : redirect(open);
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export async function action({ request, params }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId, appId } = ParamsSchema.parse(params);
    const { wish } = await parseForm(request, StartFormSchema);
    await apiClient.useCase.startQuickEdit({
      organisation_ref_id: organisationId,
      app_ref_id: appId,
      wish,
    });
    return redirect(
      (await openOne(apiClient, organisationId, appId)) ??
        // It is over already, and then on top of the others.
        appQuickEdits(organisationId, appId),
    );
  } catch (error) {
    return handleActionApiError(error);
  }
}

// What somebody is writing stays, also if another member starts one meanwhile.
export const shouldRevalidate = () => false;

/** Asks what should change, which starts a quick edit. */
export default function NewQuickEdit() {
  const { organisationId, appId } = useParams();
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const inputsEnabled = navigation.state === "idle";

  return (
    <EntityPanel
      kind="leaflet"
      fakeKey={`apps/${appId}/quick-edits/new`}
      showPosition={false}
      returnLocation={appQuickEdits(organisationId as string, appId as string)}
      inputsEnabled={inputsEnabled}
    >
      <GlobalError actionResult={actionData} />

      <SectionCard
        title="New quick edit"
        actions={
          <SectionActions
            id="quick-edit-start"
            inputsEnabled={inputsEnabled}
            actions={[
              ActionSingle({ text: "Start", value: "start", highlight: true }),
            ]}
          />
        }
      >
        <FormControl fullWidth>
          <InputLabel htmlFor="wish">What should change?</InputLabel>
          <OutlinedInput
            id="wish"
            label="What should change?"
            name="wish"
            multiline
            minRows={5}
            // As long as the server takes.
            slotProps={{ input: { maxLength: 10000 } }}
            readOnly={!inputsEnabled}
            disabled={!inputsEnabled}
            defaultValue=""
          />
          <FieldError actionResult={actionData} fieldName="/wish" />
        </FormControl>
      </SectionCard>
    </EntityPanel>
  );
}

export const ErrorBoundary = makeLeafletErrorBoundary(
  ({ organisationId, appId }) =>
    appQuickEdits(organisationId as string, appId as string),
  {
    notFound: () => "There is no such app, or it has no quick edits.",
    error: () => "Something went wrong with starting a quick edit.",
  },
);
