import { FormControl, InputLabel, OutlinedInput } from "@mui/material";
import { guessTimezone } from "@octopon/core/common/timezone";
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
import { useSyncExternalStore } from "react";
import type { ActionFunctionArgs, LoaderFunctionArgs } from "react-router";
import { redirectDocument, useActionData, useNavigation } from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

import { SERVICE_PROPERTIES } from "~/logic/config.server";
import { commitSession, getSession } from "~/sessions";

const InitCreateUserFormSchema = z.object({
  userEmailAddress: z.string(),
  userName: z.string(),
  userTimezone: z.string(),
  authPassword: z.string(),
  authPasswordRepeat: z.string(),
});

export async function loader({ request }: LoaderFunctionArgs) {
  const apiClient = await getGuestApiClient(request);
  const result = await apiClient.useCase.loadTopLevelInfo({});
  if (result.user) {
    return redirectDocument("/app");
  }

  return null;
}

export async function action({ request }: ActionFunctionArgs) {
  const session = await getSession(request.headers.get("Cookie"));
  const apiClient = await getGuestApiClient(request);
  const form = await parseForm(request, InitCreateUserFormSchema);

  try {
    const result = await apiClient.useCase.initCreateUserLocal({
      user_email_address: form.userEmailAddress,
      user_name: form.userName,
      user_timezone: form.userTimezone,
      auth_password: form.authPassword,
      auth_password_repeat: form.authPasswordRepeat,
    });

    session.set(AUTH_TOKEN_NAME, result.auth_token_ext);

    const headers = new Headers();
    headers.append("Set-Cookie", await commitSession(session));
    headers.append(
      "Set-Cookie",
      await saveRecoveryToken(
        result.recovery_token,
        SERVICE_PROPERTIES.sessionCookieSecure,
      ),
    );
    return redirectDocument(SHOW_RECOVERY_TOKEN_PATH, { headers });
  } catch (error) {
    return handleActionApiError(error);
  }
}

export default function InitCreateUser() {
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const inputsEnabled = navigation.state === "idle";

  // Only the browser knows, so it is UTC until the page is alive in it. It does
  // not change while somebody signs up, so there is nothing to subscribe to.
  const timezone = useSyncExternalStore(
    () => () => undefined,
    guessTimezone,
    () => "UTC",
  );

  return (
    <StandaloneContainer>
      <SmartAppBar>
        <Title />
      </SmartAppBar>

      <LifecyclePanel narrow>
        <GlobalError actionResult={actionData} />
        <SectionCard
          title="Sign up"
          actionsPosition={ActionsPosition.BELOW}
          actions={
            <SectionActions
              id="sign-up"
              inputsEnabled={inputsEnabled}
              actions={[
                ActionSingle({
                  text: "Sign up",
                  value: "sign-up",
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
          <input type="hidden" name="userTimezone" value={timezone} />
          <FieldError actionResult={actionData} fieldName="/user_timezone" />

          <FormControl fullWidth>
            <InputLabel htmlFor="userEmailAddress">Email address</InputLabel>
            <OutlinedInput
              id="userEmailAddress"
              label="Email address"
              name="userEmailAddress"
              type="email"
              autoComplete="email"
              readOnly={!inputsEnabled}
              disabled={!inputsEnabled}
              defaultValue=""
            />
            <FieldError
              actionResult={actionData}
              fieldName="/user_email_address"
            />
          </FormControl>

          <FormControl fullWidth>
            <InputLabel htmlFor="userName">Name</InputLabel>
            <OutlinedInput
              id="userName"
              label="Name"
              name="userName"
              type="text"
              autoComplete="name"
              readOnly={!inputsEnabled}
              disabled={!inputsEnabled}
              defaultValue=""
            />
            <FieldError actionResult={actionData} fieldName="/user_name" />
          </FormControl>

          <FormControl fullWidth>
            <InputLabel htmlFor="authPassword">Password</InputLabel>
            <Password
              label="Password"
              name="authPassword"
              autoComplete="new-password"
              inputsEnabled={inputsEnabled}
            />
            <FieldError actionResult={actionData} fieldName="/auth_password" />
          </FormControl>

          <FormControl fullWidth>
            <InputLabel htmlFor="authPasswordRepeat">
              Repeat password
            </InputLabel>
            <Password
              label="Repeat password"
              name="authPasswordRepeat"
              autoComplete="new-password"
              inputsEnabled={inputsEnabled}
            />
            <FieldError
              actionResult={actionData}
              fieldName="/auth_password_repeat"
            />
          </FormControl>
        </SectionCard>
      </LifecyclePanel>
    </StandaloneContainer>
  );
}

export const ErrorBoundary = makeRootErrorBoundary({
  error: () => "Something went wrong with signing up. Please try again.",
});
