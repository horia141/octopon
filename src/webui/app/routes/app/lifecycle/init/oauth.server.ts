// What signing in with Google and with Apple have in common: each has a page to
// leave from, one that they come back to, and one that signs them in. The second
// can be on another instance than the other two, as they send people back only to
// addresses that they know.
import { GLOBAL_PROPERTIES } from "@octopon/core/config-server";
import {
  getApiClientWithToken,
  getGuestApiClient,
} from "@octopon/core/infra/api-clients.server";
import { handleActionApiError } from "@octopon/core/infra/errors.server";
import {
  AUTH_TOKEN_NAME,
  SIGN_IN_PROBLEM_NAME,
} from "@octopon/core/infra/names";
import { organisationHome } from "@octopon/core/infra/routes";
import type { OauthProvider } from "@octopon/core/users/oauth/oauth-state.server";
import {
  clearOauthState,
  loadOauthState,
  saveOauthState,
} from "@octopon/core/users/oauth/oauth-state.server";
import {
  afterTheWay,
  inviteOnTheWay,
  withInvite,
} from "@octopon/core/users/sub/organisation/sub/invite/link";
import { ApiError, Env } from "@octopon/webapi-client";
import type { ApiClient, User } from "@octopon/webapi-client";
import { ReasonPhrases, StatusCodes } from "http-status-codes";
import { redirect } from "react-router";
import { z } from "zod";
import { parseQuery } from "zodix";

import { SERVICE_PROPERTIES } from "~/logic/config.server";
import { joinAfterSigningUp } from "~/routes/app/lifecycle/invite/join.server";
import { commitSession, getSession } from "~/sessions";

const LOGIN_PATH = "/app/lifecycle/login/local/login";

/** What they come back with. */
export const AnswerSchema = z.object({
  state: z.string(),
  code: z.string().optional(),
  error: z.string().optional(),
  /** Their name, which only Apple says, and only the first time. */
  user: z.string().optional(),
});

const SignInSchema = z.object({
  state: z.string(),
  code: z.string(),
  timezone: z.string().default("UTC"),
});

function unauthorized(): Response {
  return new Response(ReasonPhrases.UNAUTHORIZED, {
    status: StatusCodes.UNAUTHORIZED,
  });
}

/**
 * The page that they come back to, which has to be registered there. Google takes
 * one of a local web UI. Apple wants https and a domain, so it is the hosted one.
 */
function readyUrlOf(provider: OauthProvider): string {
  return new URL(
    `/app/lifecycle/init/${provider}/ready`,
    provider === "google" && GLOBAL_PROPERTIES.env === Env.LOCAL
      ? SERVICE_PROPERTIES.webUiUrl
      : GLOBAL_PROPERTIES.hostedGlobalWebUiUrl,
  ).toString();
}

/** Where somebody goes who leaves with this request, once they are back. */
export function urlsOnTheWay(request: Request, provider: OauthProvider) {
  const inviteId = inviteOnTheWay(request.url);
  const timezone = new URL(request.url).searchParams.get("timezone");

  const successUrl = new URL(
    `/app/lifecycle/init/${provider}/create-or-login-user`,
    SERVICE_PROPERTIES.webUiUrl,
  );
  if (timezone !== null) {
    successUrl.searchParams.set("timezone", timezone);
  }
  if (inviteId !== null) {
    successUrl.searchParams.set("invite", inviteId);
  }

  return {
    ready_url: readyUrlOf(provider),
    callback_success_url: successUrl.toString(),
    callback_failure_url: new URL(
      withInvite(LOGIN_PATH, inviteId),
      SERVICE_PROPERTIES.webUiUrl,
    ).toString(),
  };
}

/** Sends them there, and remembers which state they left with. */
export async function leave(
  provider: OauthProvider,
  to: { authorisation_url: string; state: string },
): Promise<Response> {
  return redirect(to.authorisation_url, {
    headers: {
      "Set-Cookie": await saveOauthState(
        provider,
        to.state,
        SERVICE_PROPERTIES.sessionCookieSecure,
      ),
    },
  });
}

/**
 * Sends whoever came back on to where they left from, with their code. Anybody
 * can write a state. So only one that the server signed is followed, which is
 * what `check` finds out, and only to this web UI.
 */
export async function goOn(
  answer: z.infer<typeof AnswerSchema>,
  check: () => Promise<{
    callback_success_url: string;
    callback_failure_url: string;
  }>,
): Promise<Response> {
  let urls;
  try {
    urls = await check();
  } catch (error) {
    if (
      error instanceof ApiError &&
      error.status === StatusCodes.UNPROCESSABLE_ENTITY
    ) {
      throw unauthorized();
    }
    throw error;
  }

  const successUrl = new URL(urls.callback_success_url);
  const failureUrl = new URL(urls.callback_failure_url);
  const ours = new URL(SERVICE_PROPERTIES.webUiUrl).origin;
  if (successUrl.origin !== ours || failureUrl.origin !== ours) {
    throw unauthorized();
  }

  if (answer.error !== undefined || answer.code === undefined) {
    return redirect(failureUrl.toString(), StatusCodes.SEE_OTHER);
  }
  successUrl.searchParams.set("state", answer.state);
  successUrl.searchParams.set("code", answer.code);
  if (answer.user !== undefined) {
    successUrl.searchParams.set("user", answer.user);
  }
  // Never with what was posted, as Apple does that.
  return redirect(successUrl.toString(), StatusCodes.SEE_OTHER);
}

/** What the server needs to know who somebody is. */
export interface SignInArgs {
  code: string;
  ready_url: string;
  user_timezone: string;
}

/**
 * Signs in whoever came back to the browser that they left from, and up if they
 * are new. If that does not work, the page to sign in says why.
 */
export async function signInWithCode(
  request: Request,
  provider: OauthProvider,
  signIn: (
    apiClient: ApiClient,
    args: SignInArgs,
  ) => Promise<{ user: User; is_new: boolean; auth_token_ext: string }>,
): Promise<Response> {
  const query = parseQuery(request, SignInSchema);
  const cookie = request.headers.get("Cookie");
  if ((await loadOauthState(provider, cookie)) !== query.state) {
    throw unauthorized();
  }

  const session = await getSession(cookie);
  const inviteId = inviteOnTheWay(request.url);
  let to: string;
  try {
    const { user, is_new, auth_token_ext } = await signIn(
      await getGuestApiClient(request),
      {
        code: query.code,
        ready_url: readyUrlOf(provider),
        user_timezone: query.timezone,
      },
    );
    session.set(AUTH_TOKEN_NAME, auth_token_ext);
    // As for whoever signs up on the page of the invite. Others accept it there.
    const organisationId =
      inviteId !== null && is_new && user.verified
        ? await joinAfterSigningUp(
            getApiClientWithToken(request, auth_token_ext),
            inviteId,
          )
        : null;
    to =
      organisationId === null
        ? afterTheWay(inviteId)
        : organisationHome(organisationId);
  } catch (error) {
    session.flash(
      SIGN_IN_PROBLEM_NAME,
      handleActionApiError(error).globalError ??
        "Signing in did not work. Please try again.",
    );
    to = withInvite(LOGIN_PATH, inviteId);
  }

  const headers = new Headers();
  headers.append("Set-Cookie", await commitSession(session));
  headers.append(
    "Set-Cookie",
    await clearOauthState(provider, SERVICE_PROPERTIES.sessionCookieSecure),
  );
  return redirect(to, { headers });
}
