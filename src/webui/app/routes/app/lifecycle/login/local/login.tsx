import { Alert, FormControl, InputLabel, OutlinedInput } from "@mui/material";
import { getGuestApiClient } from "@octopon/core/infra/api-clients.server";
import { makeRootErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { FieldError, GlobalError } from "@octopon/core/infra/component/errors";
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
import { handleActionApiError } from "@octopon/core/infra/errors.server";
import {
  AUTH_TOKEN_NAME,
  SIGN_IN_PROBLEM_NAME,
} from "@octopon/core/infra/names";
import { OauthProviderButtons } from "@octopon/core/users/component/oauth-provider-buttons";
import { Password } from "@octopon/core/users/component/password";
import {
  afterTheWay,
  inviteOnTheWay,
  invitePath,
} from "@octopon/core/users/sub/organisation/sub/invite/link";
import type { ActionFunctionArgs, LoaderFunctionArgs } from "react-router";
import {
  data,
  redirectDocument,
  useActionData,
  useLoaderData,
  useNavigation,
} from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

import { useOauthProviderButtonProps } from "~/logic/native-sign-in";
import { commitSession, getSession } from "~/sessions";

const LoginFormSchema = z.object({
  emailAddress: z.string(),
  password: z.string(),
});

export async function loader({ request }: LoaderFunctionArgs) {
  const apiClient = await getGuestApiClient(request);
  const result = await apiClient.useCase.loadTopLevelInfo({});
  const inviteId = inviteOnTheWay(request.url);
  if (result.user) {
    return redirectDocument(afterTheWay(inviteId));
  }

  // What they come back from Google or Apple with, if that did not work. It is shown once.
  const session = await getSession(request.headers.get("Cookie"));
  const signInProblem: string | null =
    session.get(SIGN_IN_PROBLEM_NAME) ?? null;
  return data(
    { inviteId, signInProblem },
    signInProblem === null
      ? {}
      : { headers: { "Set-Cookie": await commitSession(session) } },
  );
}

export async function action({ request }: ActionFunctionArgs) {
  const session = await getSession(request.headers.get("Cookie"));
  const apiClient = await getGuestApiClient(request);
  const form = await parseForm(request, LoginFormSchema);

  try {
    const result = await apiClient.useCase.loginLocal({
      email_address: form.emailAddress,
      password: form.password,
    });

    session.set(AUTH_TOKEN_NAME, result.auth_token_ext);

    return redirectDocument(afterTheWay(inviteOnTheWay(request.url)), {
      headers: { "Set-Cookie": await commitSession(session) },
    });
  } catch (error) {
    return handleActionApiError(error);
  }
}

export default function Login() {
  const { inviteId, signInProblem } = useLoaderData<typeof loader>();
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const oauthButtonProps = useOauthProviderButtonProps();
  const inputsEnabled = navigation.state === "idle";

  return (
    <StandaloneContainer>
      <SmartAppBar>
        <Title />
      </SmartAppBar>

      <LifecyclePanel narrow>
        {signInProblem !== null && actionData === undefined && (
          <Alert severity="error">{signInProblem}</Alert>
        )}
        <GlobalError actionResult={actionData} />
        <SectionCard
          title="Sign in"
          actionsPosition={ActionsPosition.BELOW}
          actions={
            <SectionActions
              id="sign-in"
              inputsEnabled={inputsEnabled}
              actions={[
                ActionSingle({
                  text: "Sign in",
                  value: "sign-in",
                  highlight: true,
                }),
                NavSingle({
                  text: "Sign up",
                  link:
                    inviteId === null
                      ? "/app/lifecycle/init/local/create-user"
                      : invitePath(inviteId),
                }),
                NavSingle({
                  text: "Reset password",
                  link: "/app/lifecycle/util/local/reset-password",
                }),
              ]}
            />
          }
        >
          <FormControl fullWidth>
            <InputLabel htmlFor="emailAddress">Email address</InputLabel>
            <OutlinedInput
              id="emailAddress"
              label="Email address"
              name="emailAddress"
              type="email"
              autoComplete="email"
              readOnly={!inputsEnabled}
              disabled={!inputsEnabled}
              defaultValue=""
            />
            <FieldError actionResult={actionData} fieldName="/email_address" />
          </FormControl>

          <FormControl fullWidth>
            <InputLabel htmlFor="password">Password</InputLabel>
            <Password
              label="Password"
              name="password"
              autoComplete="current-password"
              inputsEnabled={inputsEnabled}
            />
            <FieldError actionResult={actionData} fieldName="/password" />
          </FormControl>
        </SectionCard>
        <OauthProviderButtons inviteId={inviteId} {...oauthButtonProps} />
      </LifecyclePanel>
    </StandaloneContainer>
  );
}

export const ErrorBoundary = makeRootErrorBoundary({
  error: () => "Something went wrong with signing in. Please try again.",
});
