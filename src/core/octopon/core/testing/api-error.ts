// An error from the web API, as the generated client throws it, for a test to
// make the fake client fail with:
//
//   apiClient.apps.appCreate.mockRejectedValue(makeApiError(409, { ... }));
import { ApiError } from "@octopon/webapi-client";

export function makeApiError(status: number, body: unknown = {}): ApiError {
  return new ApiError(
    { method: "POST", url: "/test" },
    { url: "/test", ok: false, status, statusText: `Status ${status}`, body },
    `Status ${status}`,
  );
}

// The body of the web API's validation error, for one field or for the form.
export function validationErrorBody(field: string | null, msg: string) {
  return {
    detail: [{ loc: field === null ? ["body"] : ["body", field], msg }],
  };
}
