// What signing in with Google and with Apple have in common: each has a page to
// leave from, one that they come back to, and one that signs them in. The second
// can be on another instance than the other two, as they send people back only to
// addresses that they know. Connecting them to an account goes the same way, with
// a first and last page of its own. In the mobile app the phone asks them instead,
// and there is only the last page, which it posts to.
import { GLOBAL_PROPERTIES } from "@octopon/core/config-server";
import {
  getApiClientWithToken,
  getGuestApiClient,
  getLoggedInApiClient,
} from "@octopon/core/infra/api-clients.server";
import { handleActionApiError } from "@octopon/core/infra/errors.server";
import {
  AUTH_TOKEN_NAME,
  SIGN_IN_PROBLEM_NAME,
} from "@octopon/core/infra/names";
import { ACCOUNT_PATH, organisationHome } from "@octopon/core/infra/routes";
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
import type { ApiClient, InviteExternalId, User } from "@octopon/webapi-client";
import { ReasonPhrases, StatusCodes } from "http-status-codes";
import { redirect, redirectDocument } from "react-router";
import { z } from "zod";
import { parseForm, parseQuery } from "zodix";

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

const ConnectSchema = z.object({ state: z.string(), code: z.string() });

const TimezoneSchema = z.object({ timezone: z.string().default("UTC") });

const SignInSchema = ConnectSchema.merge(TimezoneSchema);

/** What the phone gave, when it asked them. */
const NativeSchema = z.object({
  code: z.string(),
  /** As in what they come back with. */
  user: z.string().optional(),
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

/** Where somebody goes who leaves to connect it, once they are back. */
export function urlsToConnect(provider: OauthProvider) {
  return {
    ready_url: readyUrlOf(provider),
    callback_success_url: new URL(
      `/app/lifecycle/link/${provider}/link-auth`,
      SERVICE_PROPERTIES.webUiUrl,
    ).toString(),
    callback_failure_url: new URL(
      ACCOUNT_PATH,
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

/** Only the browser that left with a state goes on with it. */
async function checkLeftFromHere(
  provider: OauthProvider,
  cookie: string | null,
  state: string,
): Promise<void> {
  if ((await loadOauthState(provider, cookie)) !== state) {
    throw unauthorized();
  }
}

/** What to say if it did not work. */
function problemOf(error: unknown): string {
  return (
    handleActionApiError(error).globalError ??
    "That did not work. Please try again."
  );
}

/** What the server needs to know who somebody is there. */
export interface ConnectArgs {
  code: string;
  ready_url: string;
}

/** And to have an account for them here. */
export interface SignInArgs extends ConnectArgs {
  user_timezone: string;
}

/** The same, when the phone asked them. They came back to no page then. */
export interface ConnectNativelyArgs {
  code: string;
}

export interface SignInNativelyArgs extends ConnectNativelyArgs {
  user_timezone: string;
}

interface SignedIn {
  user: User;
  is_new: boolean;
  auth_token_ext: string;
}

/**
 * Signs somebody in, and up if they are new, and gives where they go then and with
 * which session. If that does not work, the page to sign in says why.
 */
async function signInAs(
  request: Request,
  inviteId: InviteExternalId | null,
  signIn: (apiClient: ApiClient) => Promise<SignedIn>,
): Promise<{ to: string; sessionCookie: string }> {
  const session = await getSession(request.headers.get("Cookie"));
  let to: string;
  try {
    const { user, is_new, auth_token_ext } = await signIn(
      await getGuestApiClient(request),
    );
    session.set(AUTH_TOKEN_NAME, auth_token_ext);
    // As for whoever signs up on the page of the invite. Others accept it there.
    const organisationId =
      inviteId !== null && is_new && user.verified
        ? await joinAfterSigningUp(
            await getApiClientWithToken(request, auth_token_ext),
            inviteId,
          )
        : null;
    to =
      organisationId === null
        ? afterTheWay(inviteId)
        : organisationHome(organisationId);
  } catch (error) {
    session.flash(SIGN_IN_PROBLEM_NAME, problemOf(error));
    to = withInvite(LOGIN_PATH, inviteId);
  }
  return { to, sessionCookie: await commitSession(session) };
}

/** Signs in whoever came back to the browser that they left from. */
export async function signInWithCode(
  request: Request,
  provider: OauthProvider,
  signIn: (apiClient: ApiClient, args: SignInArgs) => Promise<SignedIn>,
): Promise<Response> {
  const query = parseQuery(request, SignInSchema);
  await checkLeftFromHere(provider, request.headers.get("Cookie"), query.state);

  const { to, sessionCookie } = await signInAs(
    request,
    inviteOnTheWay(request.url),
    (apiClient) =>
      signIn(apiClient, {
        code: query.code,
        ready_url: readyUrlOf(provider),
        user_timezone: query.timezone,
      }),
  );

  const headers = new Headers();
  headers.append("Set-Cookie", sessionCookie);
  headers.append(
    "Set-Cookie",
    await clearOauthState(provider, SERVICE_PROPERTIES.sessionCookieSecure),
  );
  return redirect(to, { headers });
}

/**
 * Signs in whom the phone asked. They never left, so there is no state to check. That
 * another site has somebody post a code of its own is refused for all that we have
 * posted to us.
 */
export async function signInNatively(
  request: Request,
  signIn: (
    apiClient: ApiClient,
    args: SignInNativelyArgs,
    userJson: string | null,
  ) => Promise<SignedIn>,
): Promise<Response> {
  const { timezone } = parseQuery(request, TimezoneSchema);
  const inviteId = inviteOnTheWay(request.url);
  const form = await parseForm(request, NativeSchema);

  const { to, sessionCookie } = await signInAs(request, inviteId, (apiClient) =>
    signIn(
      apiClient,
      { code: form.code, user_timezone: timezone },
      form.user ?? null,
    ),
  );
  return redirectDocument(to, { headers: { "Set-Cookie": sessionCookie } });
}

/** The `Set-Cookie` with why it could not be connected, or null if it was. */
async function connectOrSayWhyNot(
  request: Request,
  connect: () => Promise<unknown>,
): Promise<string | null> {
  try {
    await connect();
    return null;
  } catch (error) {
    const session = await getSession(request.headers.get("Cookie"));
    session.flash(SIGN_IN_PROBLEM_NAME, problemOf(error));
    return await commitSession(session);
  }
}

/**
 * Connects what somebody has there to the account that they are signed in to. Unlike
 * signing in, it never makes a user, or signs in as another. If that does not
 * work, the account page says why.
 */
export async function connectWithCode(
  request: Request,
  provider: OauthProvider,
  connect: (apiClient: ApiClient, args: ConnectArgs) => Promise<unknown>,
): Promise<Response> {
  const query = parseQuery(request, ConnectSchema);
  await checkLeftFromHere(provider, request.headers.get("Cookie"), query.state);
  const apiClient = await getLoggedInApiClient(request);

  const problemCookie = await connectOrSayWhyNot(request, () =>
    connect(apiClient, { code: query.code, ready_url: readyUrlOf(provider) }),
  );

  const headers = new Headers();
  headers.append(
    "Set-Cookie",
    await clearOauthState(provider, SERVICE_PROPERTIES.sessionCookieSecure),
  );
  if (problemCookie !== null) {
    headers.append("Set-Cookie", problemCookie);
  }
  return redirect(ACCOUNT_PATH, { headers });
}

/** The same for what the phone gave. */
export async function connectNatively(
  request: Request,
  connect: (
    apiClient: ApiClient,
    args: ConnectNativelyArgs,
  ) => Promise<unknown>,
): Promise<Response> {
  const { code } = await parseForm(request, NativeSchema);
  const apiClient = await getLoggedInApiClient(request);

  const problemCookie = await connectOrSayWhyNot(request, () =>
    connect(apiClient, { code }),
  );
  return redirect(
    ACCOUNT_PATH,
    problemCookie === null ? {} : { headers: { "Set-Cookie": problemCookie } },
  );
}
