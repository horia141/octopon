import {
  FormControl,
  InputLabel,
  OutlinedInput,
  Typography,
} from "@mui/material";
import { GlobalPropertiesContext } from "@octopon/core/config-client";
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
import { AUTH_TOKEN_NAME } from "@octopon/core/infra/names";
import { Password } from "@octopon/core/users/component/password";
import {
  saveRecoveryToken,
  SHOW_RECOVERY_TOKEN_PATH,
} from "@octopon/core/users/recovery-token.server";
import { OctoponAuthProvider } from "@octopon/webapi-client";
import { useContext } from "react";
import type { ActionFunctionArgs } from "react-router";
import { redirectDocument, useActionData, useNavigation } from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

import { SERVICE_PROPERTIES } from "~/logic/config.server";
import { commitSession, getSession } from "~/sessions";

const ResetPasswordFormSchema = z.object({
  emailAddress: z.string(),
  recoveryToken: z.string(),
  newPassword: z.string(),
  newPasswordRepeat: z.string(),
});

export async function action({ request }: ActionFunctionArgs) {
  const session = await getSession(request.headers.get("Cookie"));
  const apiClient = await getGuestApiClient(request);
  const form = await parseForm(request, ResetPasswordFormSchema);

  try {
    const resetPasswordResult = await apiClient.useCase.resetPassword({
      email_address: form.emailAddress,
      recovery_token: form.recoveryToken,
      new_password: form.newPassword,
      new_password_repeat: form.newPasswordRepeat,
    });

    const loginResult = await apiClient.useCase.loginLocal({
      email_address: form.emailAddress,
      password: form.newPassword,
    });

    session.set(AUTH_TOKEN_NAME, loginResult.auth_token_ext);

    const headers = new Headers();
    headers.append("Set-Cookie", await commitSession(session));
    headers.append(
      "Set-Cookie",
      await saveRecoveryToken(
        resetPasswordResult.new_recovery_token,
        SERVICE_PROPERTIES.sessionCookieSecure,
      ),
    );
    return redirectDocument(SHOW_RECOVERY_TOKEN_PATH, { headers });
  } catch (error) {
    return handleActionApiError(error);
  }
}

export default function ResetPassword() {
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const inputsEnabled = navigation.state === "idle";
  const { authProvider } = useContext(GlobalPropertiesContext);

  return (
    <StandaloneContainer>
      <SmartAppBar>
        <Title />
      </SmartAppBar>

      <LifecyclePanel narrow>
        <GlobalError actionResult={actionData} />
        <SectionCard
          title="Reset password"
          actionsPosition={ActionsPosition.BELOW}
          actions={
            <SectionActions
              id="reset-password"
              inputsEnabled={inputsEnabled}
              actions={[
                ActionSingle({
                  text: "Reset password",
                  value: "reset-password",
                  highlight: true,
                }),
                NavSingle({
                  text: "Sign in",
                  link: "/app/lifecycle/login/local/login",
                }),
              ]}
            />
          }
        >
          {authProvider === OctoponAuthProvider.LOCAL_GOOGLE_APPLE && (
            <Typography>
              If you signed up with Google or Apple, you have no password to
              reset. Sign in with that instead.
            </Typography>
          )}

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
            <InputLabel htmlFor="recoveryToken">Recovery token</InputLabel>
            <OutlinedInput
              id="recoveryToken"
              label="Recovery token"
              name="recoveryToken"
              type="text"
              autoComplete="off"
              readOnly={!inputsEnabled}
              disabled={!inputsEnabled}
              defaultValue=""
            />
            <FieldError actionResult={actionData} fieldName="/recovery_token" />
          </FormControl>

          <FormControl fullWidth>
            <InputLabel htmlFor="newPassword">New password</InputLabel>
            <Password
              label="New password"
              name="newPassword"
              autoComplete="new-password"
              inputsEnabled={inputsEnabled}
            />
            <FieldError actionResult={actionData} fieldName="/new_password" />
          </FormControl>

          <FormControl fullWidth>
            <InputLabel htmlFor="newPasswordRepeat">
              Repeat new password
            </InputLabel>
            <Password
              label="Repeat new password"
              name="newPasswordRepeat"
              autoComplete="new-password"
              inputsEnabled={inputsEnabled}
            />
            <FieldError
              actionResult={actionData}
              fieldName="/new_password_repeat"
            />
          </FormControl>
        </SectionCard>
      </LifecyclePanel>
    </StandaloneContainer>
  );
}

export const ErrorBoundary = makeRootErrorBoundary({
  error: () =>
    "Something went wrong with resetting your password. Please try again.",
});
