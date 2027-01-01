import { FormControl, InputLabel, OutlinedInput } from "@mui/material";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { makeLeafErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { FieldError, GlobalError } from "@octopon/core/infra/component/errors";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import {
  ActionSingle,
  SectionActions,
} from "@octopon/core/infra/component/section-actions";
import { SectionCard } from "@octopon/core/infra/component/section-card";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import { handleActionApiError } from "@octopon/core/infra/errors.server";
import { RefIdSchema, organisationHome } from "@octopon/core/infra/routes";
import type { ActionFunctionArgs } from "react-router";
import {
  redirect,
  useActionData,
  useNavigation,
  useParams,
} from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

const ParamsSchema = z.object({ organisationId: RefIdSchema });

const CreateAppFormSchema = z.object({
  name: z.string(),
  description: z.string().trim(),
});

export const handle = {
  displayType: DisplayType.LEAF,
  label: "New app",
};

export async function action({ request, params }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId } = ParamsSchema.parse(params);
    const form = await parseForm(request, CreateAppFormSchema);
    const { new_app } = await apiClient.useCase.createApp({
      organisation_ref_id: organisationId,
      name: form.name,
      description: form.description === "" ? null : form.description,
    });

    return redirect(`${organisationHome(organisationId)}/${new_app.ref_id}`);
  } catch (error) {
    return handleActionApiError(error);
  }
}

export default function NewApp() {
  const { organisationId } = useParams();
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const inputsEnabled = navigation.state === "idle";

  return (
    <EntityPanel
      kind="leaf"
      fakeKey="apps/new"
      showPosition={false}
      returnLocation={organisationHome(organisationId as string)}
      inputsEnabled={inputsEnabled}
    >
      <GlobalError actionResult={actionData} />

      <SectionCard
        title="New app"
        actions={
          <SectionActions
            id="app-create"
            inputsEnabled={inputsEnabled}
            actions={[
              ActionSingle({
                text: "Create",
                value: "create",
                highlight: true,
              }),
            ]}
          />
        }
      >
        <FormControl fullWidth>
          <InputLabel htmlFor="name">Name</InputLabel>
          <OutlinedInput
            id="name"
            label="Name"
            name="name"
            autoComplete="off"
            // As long as there is room for where it is kept.
            slotProps={{ input: { maxLength: 100 } }}
            readOnly={!inputsEnabled}
            disabled={!inputsEnabled}
            defaultValue=""
          />
          <FieldError actionResult={actionData} fieldName="/name" />
        </FormControl>

        <FormControl fullWidth>
          <InputLabel htmlFor="description">Description (optional)</InputLabel>
          <OutlinedInput
            id="description"
            label="Description (optional)"
            name="description"
            multiline
            minRows={3}
            // As long as the server takes.
            slotProps={{ input: { maxLength: 2000 } }}
            readOnly={!inputsEnabled}
            disabled={!inputsEnabled}
            defaultValue=""
          />
          <FieldError actionResult={actionData} fieldName="/description" />
        </FormControl>
      </SectionCard>
    </EntityPanel>
  );
}

export const ErrorBoundary = makeLeafErrorBoundary(
  ({ organisationId }) => organisationHome(organisationId as string),
  { error: () => "Something went wrong with creating the app." },
);
