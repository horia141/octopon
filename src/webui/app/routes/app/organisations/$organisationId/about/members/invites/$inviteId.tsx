import {
  FormControl,
  InputLabel,
  OutlinedInput,
  Typography,
} from "@mui/material";
import { dayOf } from "@octopon/core/common/timestamp";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { ConfirmDialog } from "@octopon/core/infra/component/confirm-dialog";
import { makeLeafErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { GlobalError } from "@octopon/core/infra/component/errors";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { ReadOnlyField } from "@octopon/core/infra/component/read-only-field";
import {
  ButtonSingle,
  SectionActions,
} from "@octopon/core/infra/component/section-actions";
import { SectionCard } from "@octopon/core/infra/component/section-card";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import {
  handleActionApiError,
  handleLoaderApiError,
} from "@octopon/core/infra/errors.server";
import { RefIdSchema, organisationMembers } from "@octopon/core/infra/routes";
import { TopLevelInfoContext } from "@octopon/core/infra/top-level-context";
import { invitePath } from "@octopon/core/users/sub/organisation/sub/invite/link";
import { inviteStatusName } from "@octopon/core/users/sub/organisation/sub/invite/status-name";
import { organisationRoleName } from "@octopon/core/users/sub/organisation/sub/membership/role-name";
import { InviteStatus } from "@octopon/webapi-client";
import { useContext, useState } from "react";
import type { ActionFunctionArgs, LoaderFunctionArgs } from "react-router";
import {
  redirect,
  useActionData,
  useLoaderData,
  useNavigation,
} from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

import { SERVICE_PROPERTIES } from "~/logic/config.server";

const ParamsSchema = z.object({
  organisationId: RefIdSchema,
  inviteId: RefIdSchema,
});

const InviteFormSchema = z.object({ intent: z.literal("revoke") });

export const handle = {
  displayType: DisplayType.LEAF,
  label: "Invite",
};

export async function loader({ request, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId, inviteId } = ParamsSchema.parse(params);
    const { invite } = await apiClient.useCase.loadInvite({
      organisation_ref_id: organisationId,
      ref_id: inviteId,
    });
    return {
      organisationId,
      invite,
      link: `${SERVICE_PROPERTIES.webUiUrl}${invitePath(invite.external_id)}`,
    };
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export async function action({ request, params }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId, inviteId } = ParamsSchema.parse(params);
    await parseForm(request, InviteFormSchema);
    await apiClient.useCase.revokeInvite({
      organisation_ref_id: organisationId,
      ref_id: inviteId,
    });
    return redirect(
      `${organisationMembers(organisationId)}/invites/${inviteId}`,
    );
  } catch (error) {
    return handleActionApiError(error);
  }
}

/** An invite, for the owners. Whoever got it sees the page that its link opens. */
export default function InviteToSend() {
  const { organisationId, invite, link } = useLoaderData<typeof loader>();
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const { user } = useContext(TopLevelInfoContext);
  const inputsEnabled = navigation.state === "idle";
  const [asksToRevoke, setAsksToRevoke] = useState(false);
  const [hasCopied, setHasCopied] = useState(false);
  const isPending = invite.status === InviteStatus.PENDING;

  async function copyLink() {
    await navigator.clipboard.writeText(link);
    setHasCopied(true);
  }

  return (
    <EntityPanel
      kind="leaf"
      key={invite.ref_id}
      fakeKey={`members/invites/${invite.ref_id}`}
      returnLocation={organisationMembers(organisationId)}
      inputsEnabled={inputsEnabled}
    >
      <GlobalError actionResult={actionData} />

      <SectionCard
        title="Invite"
        actions={
          <SectionActions
            id="invite"
            inputsEnabled={inputsEnabled}
            actions={
              isPending
                ? [
                    ButtonSingle({
                      text: hasCopied ? "Copied" : "Copy link",
                      onClick: copyLink,
                      highlight: true,
                    }),
                    ButtonSingle({
                      text: "Revoke",
                      onClick: () => setAsksToRevoke(true),
                    }),
                  ]
                : []
            }
          />
        }
      >
        <ReadOnlyField
          id="invite-email-address"
          label="Email address"
          value={invite.email_address}
        />
        <ReadOnlyField
          id="invite-role"
          label="Role"
          value={organisationRoleName(invite.role)}
        />
        <ReadOnlyField
          id="invite-status"
          label="Status"
          value={inviteStatusName(invite.status)}
        />
        <ReadOnlyField
          id="invite-created"
          label="Created"
          value={dayOf(invite.created_time, user.timezone)}
        />
        <ReadOnlyField
          id="invite-expires"
          label="Expires"
          value={dayOf(invite.expires_time, user.timezone)}
        />
        {invite.note && (
          <ReadOnlyField
            id="invite-note"
            label="Note"
            value={invite.note}
            multiline
          />
        )}

        {isPending && (
          <>
            <Typography>
              Send this link to {invite.email_address}. It works once, only for
              that address, and until it expires.
            </Typography>
            <FormControl fullWidth>
              <InputLabel htmlFor="invite-link">Link</InputLabel>
              <OutlinedInput
                id="invite-link"
                label="Link"
                readOnly
                value={link}
                onFocus={(event) => event.target.select()}
              />
            </FormControl>
          </>
        )}

        <ConfirmDialog
          open={asksToRevoke}
          onClose={() => setAsksToRevoke(false)}
          title={`Revoke the invite for ${invite.email_address}?`}
          confirm="Revoke"
          intent="revoke"
        >
          Its link stops working. To invite them after all, make a new one.
        </ConfirmDialog>
      </SectionCard>
    </EntityPanel>
  );
}

export const ErrorBoundary = makeLeafErrorBoundary(
  ({ organisationId }) => organisationMembers(organisationId as string),
  {
    notFound: () => "There is no such invite.",
    error: () => "Something went wrong with opening the invite.",
  },
);
