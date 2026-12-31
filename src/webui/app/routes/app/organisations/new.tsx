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
import { organisationHome } from "@octopon/core/infra/routes";
import type { ActionFunctionArgs } from "react-router";
import { redirect, useActionData, useNavigation } from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

const CreateOrganisationFormSchema = z.object({
  name: z.string(),
});

export const handle = {
  displayType: DisplayType.LEAF,
  label: "New organisation",
};

export async function action({ request }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);
  const form = await parseForm(request, CreateOrganisationFormSchema);

  try {
    const result = await apiClient.useCase.createOrganisation({
      name: form.name,
    });

    return redirect(organisationHome(result.new_organisation.ref_id));
  } catch (error) {
    return handleActionApiError(error);
  }
}

export default function NewOrganisation() {
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const inputsEnabled = navigation.state === "idle";

  return (
    <EntityPanel
      kind="leaf"
      fakeKey="organisations/new"
      returnLocation="/app/organisations"
      inputsEnabled={inputsEnabled}
    >
      <GlobalError actionResult={actionData} />

      <SectionCard
        title="New organisation"
        actions={
          <SectionActions
            id="organisation-create"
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
            autoComplete="organization"
            // As long as there is room for where it is kept.
            slotProps={{ input: { maxLength: 100 } }}
            readOnly={!inputsEnabled}
            disabled={!inputsEnabled}
            defaultValue=""
          />
          <FieldError actionResult={actionData} fieldName="/name" />
        </FormControl>
      </SectionCard>
    </EntityPanel>
  );
}

export const ErrorBoundary = makeLeafErrorBoundary("/app/organisations", {
  error: () => "Something went wrong with creating the organisation.",
});
