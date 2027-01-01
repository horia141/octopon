import { Box, Typography } from "@mui/material";
import {
  getApiClientWithToken,
  getGuestApiClient,
  getLoggedInApiClient,
} from "@octopon/core/infra/api-clients.server";
import { makeRootErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { GlobalError } from "@octopon/core/infra/component/errors";
import { LifecyclePanel } from "@octopon/core/infra/component/layout/lifecycle-panel";
import { StandaloneContainer } from "@octopon/core/infra/component/layout/standalone-container";
import {
  ActionSingle,
  NavSingle,
  SectionActions,
} from "@octopon/core/infra/component/section-actions";
import {
  ActionsPosition,
  SectionCard,
} from "@octopon/core/infra/component/section-card";
import { SmartAppBar } from "@octopon/core/infra/component/smart-appbar";
import { Title } from "@octopon/core/infra/component/title";
import {
  handleActionApiError,
  handleLoaderApiError,
} from "@octopon/core/infra/errors.server";
import { organisationHome } from "@octopon/core/infra/routes";
import { OauthProviderButtons } from "@octopon/core/users/component/oauth-provider-buttons";
import { SignUpFields } from "@octopon/core/users/component/sign-up-fields";
import { SHOW_RECOVERY_TOKEN_PATH } from "@octopon/core/users/recovery-token.server";
import {
  InviteIdSchema,
  invitePath,
  withInvite,
} from "@octopon/core/users/sub/organisation/sub/invite/link";
import { InviteStatus, OrganisationRole } from "@octopon/webapi-client";
import type { ActionFunctionArgs, LoaderFunctionArgs } from "react-router";
import {
  redirectDocument,
  useActionData,
  useLoaderData,
  useNavigation,
} from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

import { useOauthProviderButtonProps } from "~/logic/native-sign-in";
import {
  SignUpFormSchema,
  signUp,
} from "~/routes/app/lifecycle/init/local/sign-up.server";
import { joinAfterSigningUp } from "~/routes/app/lifecycle/invite/join.server";
import { logoutAndRedirect } from "~/routes/app/lifecycle/logout.server";

const ParamsSchema = z.object({ inviteId: InviteIdSchema });

const InviteFormSchema = z.discriminatedUnion("intent", [
  SignUpFormSchema.extend({ intent: z.literal("sign-up") }),
  z.object({ intent: z.literal("accept") }),
  z.object({ intent: z.literal("sign-out") }),
]);

export async function loader({ request, params }: LoaderFunctionArgs) {
  const apiClient = await getGuestApiClient(request);

  try {
    const { inviteId } = ParamsSchema.parse(params);
    const [invite, { user }] = await Promise.all([
      apiClient.useCase.openInvite({ external_id: inviteId }),
      apiClient.useCase.loadTopLevelInfo({}),
    ]);
    const isForThem =
      user?.email_address.toLowerCase() === invite.email_address.toLowerCase();

    if (
      user &&
      !user.verified &&
      isForThem &&
      invite.status === InviteStatus.PENDING
    ) {
      throw redirectDocument(
        withInvite("/app/lifecycle/email-verification/verify", inviteId),
      );
    }

    return {
      inviteId,
      invite,
      signedInAs: user?.email_address ?? null,
      isForThem,
    };
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export async function action({ request, params }: ActionFunctionArgs) {
  try {
    const { inviteId } = ParamsSchema.parse(params);
    const form = await parseForm(request, InviteFormSchema);

    switch (form.intent) {
      case "sign-up": {
        const { user, authToken, headers } = await signUp(request, form);
        // An address that has to be verified is so before the invite is used.
        const organisationId = user.verified
          ? await joinAfterSigningUp(
              await getApiClientWithToken(request, authToken),
              inviteId,
            )
          : null;
        return redirectDocument(
          withInvite(
            SHOW_RECOVERY_TOKEN_PATH,
            organisationId === null ? inviteId : null,
          ),
          { headers },
        );
      }

      case "accept": {
        const apiClient = await getLoggedInApiClient(request);
        const result = await apiClient.useCase.acceptInvite({
          external_id: inviteId,
        });
        return redirectDocument(organisationHome(result.organisation_ref_id));
      }

      case "sign-out":
        return await logoutAndRedirect(request, invitePath(inviteId));
    }
  } catch (error) {
    return handleActionApiError(error);
  }
}

/** Why an invite is of no use anymore, or null if it is. */
function whyNot(status: InviteStatus): string | null {
  switch (status) {
    case InviteStatus.PENDING:
      return null;
    case InviteStatus.USED:
      return "This invite was used already.";
    case InviteStatus.EXPIRED:
      return "This invite has expired.";
    case InviteStatus.REVOKED:
      return "This invite was revoked.";
  }
}

/** The page of an invite, for whoever got its link. */
export default function Invite() {
  const { inviteId, invite, signedInAs, isForThem } =
    useLoaderData<typeof loader>();
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const oauthButtonProps = useOauthProviderButtonProps();
  const inputsEnabled = navigation.state === "idle";

  const problem = whyNot(invite.status);
  const canSignUp = problem === null && signedInAs === null;
  const isForAnother = problem === null && signedInAs !== null && !isForThem;

  function actions() {
    if (problem !== null) {
      return [
        NavSingle({
          text: signedInAs === null ? "Sign in" : "Continue",
          link: "/app",
          highlight: true,
        }),
      ];
    }
    if (canSignUp) {
      return [
        ActionSingle({ text: "Sign up", value: "sign-up", highlight: true }),
        NavSingle({
          text: "Sign in",
          link: withInvite("/app/lifecycle/login/local/login", inviteId),
        }),
      ];
    }
    if (isForAnother) {
      return [
        ActionSingle({ text: "Sign out", value: "sign-out", highlight: true }),
      ];
    }
    return [ActionSingle({ text: "Accept", value: "accept", highlight: true })];
  }

  return (
    <StandaloneContainer>
      <SmartAppBar>
        <Title />
      </SmartAppBar>

      <LifecyclePanel narrow>
        <GlobalError actionResult={actionData} />
        <SectionCard
          title={`Join ${invite.organisation_name}`}
          actionsPosition={ActionsPosition.BELOW}
          actions={
            <SectionActions
              id="invite"
              inputsEnabled={inputsEnabled}
              actions={actions()}
            />
          }
        >
          <Typography>
            {invite.invited_by_name} ({invite.invited_by_email_address}) invited{" "}
            <strong>{invite.email_address}</strong> to be{" "}
            {invite.role === OrganisationRole.OWNER ? "an owner" : "a member"}{" "}
            of <strong>{invite.organisation_name}</strong>.
          </Typography>

          {invite.note && (
            <Box
              component="blockquote"
              sx={{
                margin: 0,
                // The form under it starts with a label on its border.
                "&&": { marginBottom: "0.5rem" },
                paddingLeft: "0.75rem",
                borderLeft: 2,
                borderColor: "divider",
                whiteSpace: "pre-wrap",
                overflowWrap: "anywhere",
              }}
            >
              {invite.note}
            </Box>
          )}

          {problem !== null && (
            <Typography>
              {problem} If you still need one, ask {invite.invited_by_name} for
              a new one.
            </Typography>
          )}

          {isForAnother && (
            <Typography>
              You are signed in as <strong>{signedInAs}</strong>, and this
              invite is for another address. Sign out to use it.
            </Typography>
          )}

          {canSignUp && (
            <SignUpFields
              inputsEnabled={inputsEnabled}
              actionResult={actionData}
              fixedEmailAddress={invite.email_address}
            />
          )}
        </SectionCard>
        {canSignUp && (
          <OauthProviderButtons inviteId={inviteId} {...oauthButtonProps} />
        )}
      </LifecyclePanel>
    </StandaloneContainer>
  );
}

export const ErrorBoundary = makeRootErrorBoundary({
  notFound: () =>
    "There is no such invite. Check that you opened all of the link.",
  error: () => "Something went wrong with the invite. Please try again.",
});
