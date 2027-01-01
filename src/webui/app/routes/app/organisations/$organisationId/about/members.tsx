import { Chip, Stack, Typography } from "@mui/material";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import {
  EntityCard,
  EntityLink,
} from "@octopon/core/infra/component/entity-card";
import { makeBranchErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { NestedOutlet } from "@octopon/core/infra/component/layout/nested-outlet";
import {
  NavSingle,
  SectionActions,
} from "@octopon/core/infra/component/section-actions";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import { handleLoaderApiError } from "@octopon/core/infra/errors.server";
import {
  RefIdSchema,
  organisationAbout,
  organisationMembers,
} from "@octopon/core/infra/routes";
import { TopLevelInfoContext } from "@octopon/core/infra/top-level-context";
import { inviteStatusName } from "@octopon/core/users/sub/organisation/sub/invite/status-name";
import { organisationRoleName } from "@octopon/core/users/sub/organisation/sub/membership/role-name";
import { InviteStatus, OrganisationRole } from "@octopon/webapi-client";
import { useContext } from "react";
import type { LoaderFunctionArgs } from "react-router";
import { useLoaderData } from "react-router";
import { z } from "zod";

const ParamsSchema = z.object({ organisationId: RefIdSchema });

export const handle = {
  displayType: DisplayType.BRANCH,
  label: "Members",
};

export async function loader({ request, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId } = ParamsSchema.parse(params);
    const about = { organisation_ref_id: organisationId };
    const [{ role }, { members }] = await Promise.all([
      apiClient.useCase.loadOrganisation(about),
      apiClient.useCase.findMembers(about),
    ]);
    return {
      organisationId,
      members,
      // Only owners can see them.
      invites:
        role === OrganisationRole.OWNER
          ? (await apiClient.useCase.findInvites(about)).invites
          : null,
    };
  } catch (error) {
    handleLoaderApiError(error);
  }
}

/** Who is in an organisation, and for its owners who is invited to it. */
export default function Members() {
  const { organisationId, members, invites } = useLoaderData<typeof loader>();
  const { user } = useContext(TopLevelInfoContext);
  const here = organisationMembers(organisationId);

  return (
    <EntityPanel
      kind="branch"
      showPosition={false}
      returnLocation={organisationAbout(organisationId)}
      count={members.length}
      actions={
        invites === null ? undefined : (
          <SectionActions
            id="members"
            inputsEnabled={true}
            actions={[NavSingle({ text: "Invite", link: `${here}/invite` })]}
          />
        )
      }
    >
      <div>
        {members.map((member) => (
          <EntityCard key={member.ref_id} entityId={`member-${member.ref_id}`}>
            <EntityLink to={`${here}/${member.ref_id}`}>
              <span>
                {member.name} ({member.email_address})
              </span>
              <Stack direction="row" spacing={0.5} sx={{ marginLeft: "auto" }}>
                {member.user_ref_id === user.ref_id && (
                  <Chip size="small" color="primary" label="You" />
                )}
                <Chip size="small" label={organisationRoleName(member.role)} />
              </Stack>
            </EntityLink>
          </EntityCard>
        ))}
      </div>

      {invites !== null && (
        <section aria-labelledby="invites-title">
          <Typography
            id="invites-title"
            component="h2"
            variant="subtitle2"
            sx={{ px: "0.75rem", pt: "1.25rem", pb: "0.25rem" }}
          >
            Invites
          </Typography>

          {invites.length === 0 ? (
            <Typography sx={{ px: "0.75rem" }}>
              Nobody was invited yet.
            </Typography>
          ) : (
            invites.map((invite) => (
              <EntityCard
                key={invite.ref_id}
                entityId={`invite-${invite.ref_id}`}
              >
                <EntityLink to={`${here}/invites/${invite.ref_id}`}>
                  <span>{invite.email_address}</span>
                  <Stack
                    direction="row"
                    spacing={0.5}
                    sx={{ marginLeft: "auto" }}
                  >
                    <Chip
                      size="small"
                      color={
                        invite.status === InviteStatus.PENDING
                          ? "primary"
                          : "default"
                      }
                      label={inviteStatusName(invite.status)}
                    />
                    <Chip
                      size="small"
                      label={organisationRoleName(invite.role)}
                    />
                  </Stack>
                </EntityLink>
              </EntityCard>
            ))
          )}
        </section>
      )}

      <NestedOutlet />
    </EntityPanel>
  );
}

export const ErrorBoundary = makeBranchErrorBoundary(
  ({ organisationId }) => organisationAbout(organisationId as string),
  { error: () => "Something went wrong with finding the members." },
);
