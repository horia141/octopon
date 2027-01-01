import { dayOf } from "@octopon/core/common/timestamp";
import { noErrorNoData } from "@octopon/core/infra/action-result";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { makeLeafErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { GlobalError } from "@octopon/core/infra/component/errors";
import {
  InlineTextRow,
  needsText,
} from "@octopon/core/infra/component/inline-text-row";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { ReadOnlyField } from "@octopon/core/infra/component/read-only-field";
import { SectionCard } from "@octopon/core/infra/component/section-card";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import {
  handleActionApiError,
  handleLoaderApiError,
} from "@octopon/core/infra/errors.server";
import {
  organisationAbout,
  organisationProperties,
  RefIdSchema,
} from "@octopon/core/infra/routes";
import { standardShouldRevalidate } from "@octopon/core/infra/section-filters";
import { TopLevelInfoContext } from "@octopon/core/infra/top-level-context";
import { OrganisationRole } from "@octopon/webapi-client";
import { useContext } from "react";
import type { ActionFunctionArgs, LoaderFunctionArgs } from "react-router";
import { useActionData, useLoaderData, useNavigation } from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

const ParamsSchema = z.object({ organisationId: RefIdSchema });

// The row that saves itself.
const PropertiesFormSchema = z.object({
  intent: z.literal("row"),
  row: z.literal("name"),
  name: z.string(),
});

export const handle = {
  displayType: DisplayType.LEAF,
  label: "Properties",
};

export async function loader({ request, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId } = ParamsSchema.parse(params);
    return await apiClient.useCase.loadOrganisation({
      organisation_ref_id: organisationId,
    });
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export async function action({ request, params }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId } = ParamsSchema.parse(params);
    const { name } = await parseForm(request, PropertiesFormSchema);
    await apiClient.useCase.updateOrganisation({
      organisation_ref_id: organisationId,
      name: { should_change: true, value: name },
    });
    return noErrorNoData();
  } catch (error) {
    return handleActionApiError(error);
  }
}

export const shouldRevalidate = standardShouldRevalidate;

/** What an organisation says about itself, which its owners can change. */
export default function OrganisationProperties() {
  const { organisation, role } = useLoaderData<typeof loader>();
  const { user } = useContext(TopLevelInfoContext);
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const inputsEnabled = navigation.state === "idle";

  return (
    <EntityPanel
      kind="leaf"
      key={organisation.ref_id}
      fakeKey={`organisations/${organisation.ref_id}/about/properties`}
      showPosition={false}
      returnLocation={organisationAbout(organisation.ref_id)}
      inputsEnabled={inputsEnabled}
    >
      <GlobalError actionResult={actionData} />

      <SectionCard title={organisation.name}>
        {role === OrganisationRole.OWNER ? (
          <InlineTextRow
            action={organisationProperties(organisation.ref_id)}
            row="name"
            field="name"
            label="Name"
            saved={organisation.name}
            inputsEnabled={inputsEnabled}
            validate={needsText("An organisation needs a name")}
            maxLength={100}
          />
        ) : (
          <ReadOnlyField
            id="organisation-name"
            label="Name"
            value={organisation.name}
          />
        )}
        <ReadOnlyField
          id="organisation-created"
          label="Created"
          value={dayOf(organisation.created_time, user.timezone)}
        />
      </SectionCard>
    </EntityPanel>
  );
}

export const ErrorBoundary = makeLeafErrorBoundary(
  ({ organisationId }) => organisationAbout(organisationId as string),
  { error: () => "Something went wrong with opening the properties." },
);
