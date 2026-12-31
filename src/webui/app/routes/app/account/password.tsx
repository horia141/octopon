import { FormControl, InputLabel, Typography } from "@mui/material";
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
import {
  handleActionApiError,
  handleLoaderApiError,
} from "@octopon/core/infra/errors.server";
import { ACCOUNT_PATH } from "@octopon/core/infra/routes";
import { Password } from "@octopon/core/users/component/password";
import {
  saveRecoveryToken,
  SHOW_RECOVERY_TOKEN_PATH,
} from "@octopon/core/users/recovery-token.server";
import { UserAuthMethod } from "@octopon/webapi-client";
import type { ActionFunctionArgs, LoaderFunctionArgs } from "react-router";
import {
  redirect,
  redirectDocument,
  useActionData,
  useLoaderData,
  useNavigation,
} from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

import { SERVICE_PROPERTIES } from "~/logic/config.server";

const PasswordFormSchema = z.discriminatedUnion("intent", [
  z.object({
    intent: z.literal("change-password"),
    currentPassword: z.string(),
    newPassword: z.string(),
    newPasswordRepeat: z.string(),
  }),
  z.object({
    intent: z.literal("add-password"),
    newPassword: z.string(),
    newPasswordRepeat: z.string(),
  }),
]);

export const handle = {
  displayType: DisplayType.LEAF,
  label: "Password",
};

export async function loader({ request }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { auth_methods } = await apiClient.useCase.loadUser({});
    return { hasPassword: auth_methods.includes(UserAuthMethod.LOCAL) };
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export async function action({ request }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);
  const form = await parseForm(request, PasswordFormSchema);

  try {
    switch (form.intent) {
      case "change-password":
        await apiClient.useCase.changePassword({
          current_password: form.currentPassword,
          new_password: form.newPassword,
          new_password_repeat: form.newPasswordRepeat,
        });
        return redirect(ACCOUNT_PATH);

      case "add-password": {
        const { new_recovery_token } = await apiClient.useCase.addLocalAuth({
          new_password: form.newPassword,
          new_password_repeat: form.newPasswordRepeat,
        });
        return redirectDocument(SHOW_RECOVERY_TOKEN_PATH, {
          headers: {
            "Set-Cookie": await saveRecoveryToken(
              new_recovery_token,
              SERVICE_PROPERTIES.sessionCookieSecure,
            ),
          },
        });
      }
    }
  } catch (error) {
    return handleActionApiError(error);
  }
}

/** Changing a password, or adding one for somebody who has none. */
export default function AccountPassword() {
  const { hasPassword } = useLoaderData<typeof loader>();
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const inputsEnabled = navigation.state === "idle";

  return (
    <EntityPanel
      kind="leaf"
      fakeKey="account/password"
      showPosition={false}
      returnLocation={ACCOUNT_PATH}
      inputsEnabled={inputsEnabled}
    >
      <GlobalError actionResult={actionData} />

      <SectionCard
        title={hasPassword ? "Change password" : "Add a password"}
        actions={
          <SectionActions
            id="account-password"
            inputsEnabled={inputsEnabled}
            actions={[
              ActionSingle({
                text: hasPassword ? "Change" : "Add",
                value: hasPassword ? "change-password" : "add-password",
                highlight: true,
              }),
            ]}
          />
        }
      >
        {hasPassword ? (
          <FormControl fullWidth>
            <InputLabel htmlFor="currentPassword">Current password</InputLabel>
            <Password
              label="Current password"
              name="currentPassword"
              autoComplete="current-password"
              inputsEnabled={inputsEnabled}
            />
            <FieldError
              actionResult={actionData}
              fieldName="/current_password"
            />
          </FormControl>
        ) : (
          <Typography>
            You can then also sign in with your email address and this password.
          </Typography>
        )}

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
    </EntityPanel>
  );
}

export const ErrorBoundary = makeLeafErrorBoundary(() => ACCOUNT_PATH, {
  error: () => "Something went wrong with opening your password.",
});
