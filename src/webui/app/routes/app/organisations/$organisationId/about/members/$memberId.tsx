import { Typography } from "@mui/material";
import { dayOf } from "@octopon/core/common/timestamp";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { ConfirmDialog } from "@octopon/core/infra/component/confirm-dialog";
import { makeLeafErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { GlobalError } from "@octopon/core/infra/component/errors";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { ReadOnlyField } from "@octopon/core/infra/component/read-only-field";
import {
  ActionSingle,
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
import type { StrataLabelInput } from "@octopon/core/infra/strata/strata-label";
import { TopLevelInfoContext } from "@octopon/core/infra/top-level-context";
import { organisationRoleName } from "@octopon/core/users/sub/organisation/sub/membership/role-name";
import { OrganisationRole } from "@octopon/webapi-client";
import type { LoadMemberResult } from "@octopon/webapi-client";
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

const ParamsSchema = z.object({
  organisationId: RefIdSchema,
  memberId: RefIdSchema,
});

const MemberFormSchema = z.object({
  intent: z.enum(["make-owner", "make-member", "remove", "leave"]),
});

export const handle = {
  displayType: DisplayType.LEAF,
  label: ({ loaderData }: StrataLabelInput) =>
    (loaderData as LoadMemberResult | undefined)?.member.name ?? "Member",
};

export async function loader({ request, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId, memberId } = ParamsSchema.parse(params);
    const result = await apiClient.useCase.loadMember({
      organisation_ref_id: organisationId,
      ref_id: memberId,
    });
    return { organisationId, ...result };
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export async function action({ request, params }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId, memberId } = ParamsSchema.parse(params);
    const { intent } = await parseForm(request, MemberFormSchema);
    const about = { organisation_ref_id: organisationId, ref_id: memberId };

    switch (intent) {
      case "make-owner":
      case "make-member":
        await apiClient.useCase.changeMemberRole({
          ...about,
          role:
            intent === "make-owner"
              ? OrganisationRole.OWNER
              : OrganisationRole.MEMBER,
        });
        return redirect(`${organisationMembers(organisationId)}/${memberId}`);

      case "remove":
        await apiClient.useCase.removeMember(about);
        return redirect(organisationMembers(organisationId));

      case "leave":
        await apiClient.useCase.leaveOrganisation({
          organisation_ref_id: organisationId,
        });
        return redirect("/app");
    }
  } catch (error) {
    return handleActionApiError(error);
  }
}

/** Somebody who is in the organisation, who can be the one who looks. */
export default function Member() {
  const { organisationId, member, is_only_owner } =
    useLoaderData<typeof loader>();
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const { user, organisation } = useContext(TopLevelInfoContext);
  const inputsEnabled = navigation.state === "idle";
  const [asksFor, setAsksFor] = useState<
    "make-member" | "remove" | "leave" | null
  >(null);

  const isMe = member.user_ref_id === user.ref_id;
  const amOwner = organisation?.role === OrganisationRole.OWNER;
  const isOwner = member.role === OrganisationRole.OWNER;

  function actions() {
    if (isMe && is_only_owner) {
      return [];
    }
    if (isMe) {
      return [
        ...(isOwner
          ? [
              ButtonSingle({
                text: "Become a member",
                onClick: () => setAsksFor("make-member"),
              }),
            ]
          : []),
        ButtonSingle({ text: "Leave", onClick: () => setAsksFor("leave") }),
      ];
    }
    if (amOwner) {
      return [
        isOwner
          ? ActionSingle({ text: "Make a member", value: "make-member" })
          : ActionSingle({ text: "Make an owner", value: "make-owner" }),
        ButtonSingle({ text: "Remove", onClick: () => setAsksFor("remove") }),
      ];
    }
    return [];
  }

  return (
    <EntityPanel
      kind="leaf"
      key={member.ref_id}
      fakeKey={`members/${member.ref_id}`}
      returnLocation={organisationMembers(organisationId)}
      inputsEnabled={inputsEnabled}
    >
      <GlobalError actionResult={actionData} />

      <SectionCard
        title={member.name}
        actions={
          <SectionActions
            id="member"
            inputsEnabled={inputsEnabled}
            actions={actions()}
          />
        }
      >
        <ReadOnlyField id="member-name" label="Name" value={member.name} />
        <ReadOnlyField
          id="member-email-address"
          label="Email address"
          value={member.email_address}
        />
        <ReadOnlyField
          id="member-role"
          label="Role"
          value={organisationRoleName(member.role)}
        />
        <ReadOnlyField
          id="member-joined"
          label="Joined"
          value={dayOf(member.joined_time, user.timezone)}
        />

        {isMe && is_only_owner && (
          <Typography>
            You are the only owner, and an organisation needs one. To leave it
            or become a member, make somebody else an owner first.
          </Typography>
        )}

        <ConfirmDialog
          open={asksFor === "make-member"}
          onClose={() => setAsksFor(null)}
          title="Become a member?"
          confirm="Become a member"
          intent="make-member"
        >
          You can no longer invite people or manage members. Only another owner
          can make you one again.
        </ConfirmDialog>
        <ConfirmDialog
          open={asksFor === "remove"}
          onClose={() => setAsksFor(null)}
          title={`Remove ${member.name}?`}
          confirm="Remove"
          intent="remove"
        >
          They can no longer open the organisation and its apps. To have them
          back, invite them again.
        </ConfirmDialog>
        <ConfirmDialog
          open={asksFor === "leave"}
          onClose={() => setAsksFor(null)}
          title={`Leave ${organisation?.name ?? "the organisation"}?`}
          confirm="Leave"
          intent="leave"
        >
          You can no longer open it and its apps. Only an owner can invite you
          back.
        </ConfirmDialog>
      </SectionCard>
    </EntityPanel>
  );
}

export const ErrorBoundary = makeLeafErrorBoundary(
  ({ organisationId }) => organisationMembers(organisationId as string),
  {
    notFound: () => "There is no such member. They may have left.",
    error: () => "Something went wrong with opening the member.",
  },
);
