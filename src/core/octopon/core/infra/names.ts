/** The names that the programs know each other's things by. The Python code has the same. */
export const UNIVERSE_HEADER = "X-Octopon-Universe";
export const ENV_HEADER = "X-Octopon-Env";
export const INSTANCE_HEADER = "X-Octopon-Instance";
export const VERSION_HEADER = "X-Octopon-Version";
export const FRONTDOOR_HEADER = "X-Octopon-FrontDoor";
export const TRACE_ID_HEADER = "X-Jupiter-Trace-Id";

/** The cookies of the sites. */
export const SESSION_COOKIE_NAME = "_octopon_session";
export const RECOVERY_TOKEN_COOKIE_NAME = "_octopon_recovery_token";
export const OS_COLOR_SCHEME_COOKIE_NAME = "_octopon_os_color_scheme";
export const LAST_ORGANISATION_COOKIE_NAME = "_octopon_last_organisation";
export const FRONTDOOR_COOKIE_NAME = "_octopon_frontdoor";
export const DEVICE_COOKIE_NAME = "_octopon_device";
export const GOOGLE_OAUTH_STATE_COOKIE_NAME = "_octopon_google_oauth_state";
export const APPLE_OAUTH_STATE_COOKIE_NAME = "_octopon_apple_oauth_state";

/** What the token of whoever is signed in is called in their session. */
export const AUTH_TOKEN_NAME = "authTokenExt";

/** What went wrong with signing in elsewhere, or connecting that, until it is shown. */
export const SIGN_IN_PROBLEM_NAME = "signInProblem";
