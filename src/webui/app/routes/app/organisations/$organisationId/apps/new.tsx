import { FormControl, InputLabel, OutlinedInput } from "@mui/material";
import { TemplatePicker } from "@octopon/core/apps/sub/template/component/template-picker";
import { aFieldError } from "@octopon/core/infra/action-result";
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
import {
  handleActionApiError,
  handleLoaderApiError,
} from "@octopon/core/infra/errors.server";
import { RefIdSchema, organisationHome } from "@octopon/core/infra/routes";
import type { ActionFunctionArgs, LoaderFunctionArgs } from "react-router";
import {
  redirect,
  useActionData,
  useLoaderData,
  useNavigation,
  useParams,
} from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

const ParamsSchema = z.object({ organisationId: RefIdSchema });

const CreateAppFormSchema = z.object({
  name: z.string(),
  description: z.string().trim(),
  // Not there if none is picked.
  template: z.string().optional(),
});

export const handle = {
  displayType: DisplayType.LEAF,
  label: "New app",
};

export async function loader({ request }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    return await apiClient.useCase.findAppTemplates({});
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export async function action({ request, params }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId } = ParamsSchema.parse(params);
    const form = await parseForm(request, CreateAppFormSchema);
    if (form.template === undefined) {
      return aFieldError("/template", "Pick what the app starts from");
    }
    const { new_app } = await apiClient.useCase.createApp({
      organisation_ref_id: organisationId,
      name: form.name,
      description: form.description === "" ? null : form.description,
      template: form.template,
    });

    return redirect(`${organisationHome(organisationId)}/${new_app.ref_id}`);
  } catch (error) {
    return handleActionApiError(error);
  }
}

export default function NewApp() {
  const { organisationId } = useParams();
  const { templates } = useLoaderData<typeof loader>();
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const inputsEnabled = navigation.state === "idle";
  // And not on the way to somewhere else.
  const isBeingMade = navigation.formMethod === "POST";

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
                text: isBeingMade ? "Creating…" : "Create",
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

        <TemplatePicker
          templates={templates}
          inputsEnabled={inputsEnabled}
          actionResult={actionData}
        />
      </SectionCard>
    </EntityPanel>
  );
}

export const ErrorBoundary = makeLeafErrorBoundary(
  ({ organisationId }) => organisationHome(organisationId as string),
  { error: () => "Something went wrong with creating the app." },
);
