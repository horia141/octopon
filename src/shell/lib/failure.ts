/** Why the web UI could not be opened. */
export enum FailureReason {
  // The server gave no answer for so many seconds, which is the detail.
  TIMEOUT = "timeout",
  // The app could not even try. The detail says why.
  NOT_STARTED = "not-started",
  // There was no way to the server. The detail is what Chromium calls that.
  UNREACHABLE = "unreachable",
  // The server answered that it has a problem. The detail is the status.
  SERVER_ERROR = "server-error",
}

/** The query of the error page, for a failure. */
export function failureQuery(
  reason: FailureReason,
  detail: string | number,
): Record<string, string> {
  return { reason, detail: String(detail) };
}

/** What the error page tells people of a failure. */
export function describeFailure(query: URLSearchParams): string {
  const detail = query.get("detail");
  switch (query.get("reason")) {
    case FailureReason.TIMEOUT:
      return `The server gave no answer for ${detail} seconds.`;
    case FailureReason.NOT_STARTED:
      return `Something is wrong with this app: ${detail}`;
    case FailureReason.UNREACHABLE:
      return `${describeUnreachable(detail ?? "")} (${detail})`;
    case FailureReason.SERVER_ERROR:
      return `The server has a problem, and answered with error ${detail}.`;
    default:
      // A phone shows this page with no reason.
      return "The server can't be reached. It may be down, or you may be offline.";
  }
}

function describeUnreachable(error: string): string {
  switch (error) {
    case "ERR_INTERNET_DISCONNECTED":
      return "You seem to be offline.";
    case "ERR_NAME_NOT_RESOLVED":
      return "The address of the server can't be found. You may be offline.";
    case "ERR_CONNECTION_REFUSED":
      return "The server does not take connections. It may be down.";
    case "ERR_TIMED_OUT":
    case "ERR_CONNECTION_TIMED_OUT":
      return "The server gave no answer.";
  }
  return /^ERR_(CERT|SSL)_/u.test(error)
    ? "The connection to the server is not secure."
    : "The server can't be reached.";
}
