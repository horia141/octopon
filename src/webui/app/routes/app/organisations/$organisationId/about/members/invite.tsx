import {
  FormControl,
  InputLabel,
  MenuItem,
  OutlinedInput,
  Select,
} from "@mui/material";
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
import { RefIdSchema, organisationMembers } from "@octopon/core/infra/routes";
import { organisationRoleName } from "@octopon/core/users/sub/organisation/sub/membership/role-name";
import { OrganisationRole } from "@octopon/webapi-client";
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

const InviteFormSchema = z.object({
  emailAddress: z.string(),
  role: z.nativeEnum(OrganisationRole),
  note: z.string().trim(),
});

export const handle = {
  displayType: DisplayType.LEAF,
  label: "Invite somebody",
};

export async function action({ request, params }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId } = ParamsSchema.parse(params);
    const form = await parseForm(request, InviteFormSchema);
    const { new_invite } = await apiClient.useCase.createInvite({
      organisation_ref_id: organisationId,
      email_address: form.emailAddress,
      role: form.role,
      note: form.note === "" ? null : form.note,
    });

    return redirect(
      `${organisationMembers(organisationId)}/invites/${new_invite.ref_id}`,
    );
  } catch (error) {
    return handleActionApiError(error);
  }
}

export default function InviteSomebody() {
  const { organisationId } = useParams();
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const inputsEnabled = navigation.state === "idle";

  return (
    <EntityPanel
      kind="leaf"
      fakeKey="members/invite/new"
      showPosition={false}
      returnLocation={organisationMembers(organisationId as string)}
      inputsEnabled={inputsEnabled}
    >
      <GlobalError actionResult={actionData} />

      <SectionCard
        title="Invite somebody"
        actions={
          <SectionActions
            id="invite-create"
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
          <InputLabel htmlFor="emailAddress">Their email address</InputLabel>
          <OutlinedInput
            id="emailAddress"
            label="Their email address"
            name="emailAddress"
            type="email"
            autoComplete="off"
            readOnly={!inputsEnabled}
            disabled={!inputsEnabled}
            defaultValue=""
          />
          <FieldError actionResult={actionData} fieldName="/email_address" />
        </FormControl>

        <FormControl fullWidth>
          <InputLabel id="role-label">Role</InputLabel>
          <Select
            labelId="role-label"
            id="role"
            label="Role"
            name="role"
            readOnly={!inputsEnabled}
            disabled={!inputsEnabled}
            defaultValue={OrganisationRole.MEMBER}
          >
            {[OrganisationRole.MEMBER, OrganisationRole.OWNER].map((role) => (
              <MenuItem key={role} value={role}>
                {organisationRoleName(role)}
              </MenuItem>
            ))}
          </Select>
          <FieldError actionResult={actionData} fieldName="/role" />
        </FormControl>

        <FormControl fullWidth>
          <InputLabel htmlFor="note">Note (optional)</InputLabel>
          <OutlinedInput
            id="note"
            label="Note (optional)"
            name="note"
            multiline
            minRows={2}
            // As long as the server takes.
            slotProps={{ input: { maxLength: 500 } }}
            readOnly={!inputsEnabled}
            disabled={!inputsEnabled}
            defaultValue=""
          />
          <FieldError actionResult={actionData} fieldName="/note" />
        </FormControl>
      </SectionCard>
    </EntityPanel>
  );
}

export const ErrorBoundary = makeLeafErrorBoundary(
  ({ organisationId }) => organisationMembers(organisationId as string),
  {
    notFound: () => "Only an owner of the organisation can invite somebody.",
    error: () => "Something went wrong with creating the invite.",
  },
);
