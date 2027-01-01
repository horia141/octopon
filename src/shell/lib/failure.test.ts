import { describe, expect, it } from "vitest";

import {
  describeFailure,
  failureQuery,
  FailureReason,
} from "#/shell/lib/failure";

describe("what people are told of a failure", () => {
  it.each([
    [FailureReason.TIMEOUT, 15, "The server gave no answer for 15 seconds."],
    [
      FailureReason.NOT_STARTED,
      "no address",
      "Something is wrong with this app: no address",
    ],
    [
      FailureReason.SERVER_ERROR,
      502,
      "The server has a problem, and answered with error 502.",
    ],
    [
      FailureReason.UNREACHABLE,
      "ERR_INTERNET_DISCONNECTED",
      "You seem to be offline. (ERR_INTERNET_DISCONNECTED)",
    ],
    [
      FailureReason.UNREACHABLE,
      "ERR_NAME_NOT_RESOLVED",
      "The address of the server can't be found. You may be offline. (ERR_NAME_NOT_RESOLVED)",
    ],
    [
      FailureReason.UNREACHABLE,
      "ERR_CONNECTION_REFUSED",
      "The server does not take connections. It may be down. (ERR_CONNECTION_REFUSED)",
    ],
    [
      FailureReason.UNREACHABLE,
      "ERR_TIMED_OUT",
      "The server gave no answer. (ERR_TIMED_OUT)",
    ],
    [
      FailureReason.UNREACHABLE,
      "ERR_CERT_DATE_INVALID",
      "The connection to the server is not secure. (ERR_CERT_DATE_INVALID)",
    ],
    [
      FailureReason.UNREACHABLE,
      "ERR_FAILED",
      "The server can't be reached. (ERR_FAILED)",
    ],
  ])("is right for %s with %s", (reason, detail, text) => {
    const query = new URLSearchParams(failureQuery(reason, detail));

    expect(describeFailure(query)).toBe(text);
  });

  it("makes sense when nothing is known of it", () => {
    expect(describeFailure(new URLSearchParams())).toMatch(
      /^The server can't be reached\./u,
    );
  });
});
