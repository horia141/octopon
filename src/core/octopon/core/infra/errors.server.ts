import { ApiError } from "@octopon/webapi-client";
import { ReasonPhrases, StatusCodes } from "http-status-codes";
import { ZodError } from "zod";

import type { SomeErrorNoData } from "#/core/infra/action-result";
import { validationErrorToUIErrorInfo } from "#/core/infra/action-result";

function notFoundResponse(): Response {
  return new Response(ReasonPhrases.NOT_FOUND, {
    status: StatusCodes.NOT_FOUND,
    statusText: ReasonPhrases.NOT_FOUND,
  });
}

/**
 * Turn whatever a loader threw into a response the route error boundary can
 * render. Always throws, so call it as the whole body of a `catch`.
 */
export function handleLoaderApiError(error: unknown): never {
  // A response thrown by the loader itself is already the intended outcome.
  if (error instanceof Response) {
    throw error;
  }

  if (error instanceof ApiError) {
    // An unparseable id reads the same as a missing entity to the user, and so
    // does a place that isn't there for them: the web API answers 406 for what
    // is off for this instance or this user's role. For a user who is not there
    // it answers 410.
    if (
      error.status === StatusCodes.NOT_FOUND ||
      error.status === StatusCodes.GONE ||
      error.status === StatusCodes.UNPROCESSABLE_ENTITY ||
      error.status === StatusCodes.NOT_ACCEPTABLE
    ) {
      throw notFoundResponse();
    }

    throw new Response(ReasonPhrases.INTERNAL_SERVER_ERROR, {
      status: StatusCodes.INTERNAL_SERVER_ERROR,
      statusText: error.message,
    });
  }

  // Params that failed to parse describe a route that cannot exist.
  if (error instanceof ZodError) {
    throw notFoundResponse();
  }

  if (error instanceof Error) {
    throw error;
  }

  throw new Response(ReasonPhrases.INTERNAL_SERVER_ERROR, {
    status: StatusCodes.INTERNAL_SERVER_ERROR,
  });
}

/**
 * Like {@link handleLoaderApiError}, except that the failures a user can fix by
 * editing the form come back as action data instead of being thrown. The web API
 * reports those as either a validation error or a conflict.
 */
export function handleActionApiError(
  error: unknown,
  intent?: string,
): SomeErrorNoData {
  if (
    error instanceof ApiError &&
    (error.status === StatusCodes.UNPROCESSABLE_ENTITY ||
      error.status === StatusCodes.CONFLICT)
  ) {
    return validationErrorToUIErrorInfo(error.body, intent);
  }

  return handleLoaderApiError(error);
}
