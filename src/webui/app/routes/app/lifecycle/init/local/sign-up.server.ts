import { getGuestApiClient } from "@octopon/core/infra/api-clients.server";
import { AUTH_TOKEN_NAME } from "@octopon/core/infra/names";
import { saveRecoveryToken } from "@octopon/core/users/recovery-token.server";
import { z } from "zod";

import { SERVICE_PROPERTIES } from "~/logic/config.server";
import { commitSession, getSession } from "~/sessions";

/** What the `SignUpFields` post. */
export const SignUpFormSchema = z.object({
  userEmailAddress: z.string(),
  userName: z.string(),
  userTimezone: z.string(),
  authPassword: z.string(),
  authPasswordRepeat: z.string(),
});

/**
 * Makes an account. The headers of what is returned sign its user in, and hand
 * the recovery token to the page that shows it.
 */
export async function signUp(
  request: Request,
  form: z.infer<typeof SignUpFormSchema>,
) {
  const session = await getSession(request.headers.get("Cookie"));
  const apiClient = await getGuestApiClient(request);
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
  return { user: result.new_user, authToken: result.auth_token_ext, headers };
}
