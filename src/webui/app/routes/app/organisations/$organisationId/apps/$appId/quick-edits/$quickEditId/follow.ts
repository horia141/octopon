import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { handleLoaderApiError } from "@octopon/core/infra/errors.server";
import {
  followUseCase,
  placeToGoOnFrom,
} from "@octopon/core/infra/follow-use-case.server";
import { RefIdSchema } from "@octopon/core/infra/routes";
import type { LoaderFunctionArgs } from "react-router";
import { z } from "zod";

const ParamsSchema = z.object({
  organisationId: RefIdSchema,
  quickEditId: RefIdSchema,
});

/** What happens in a quick edit, for the page that has it open. */
export async function loader({ request, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId, quickEditId } = ParamsSchema.parse(params);
    return await followUseCase(
      apiClient,
      "/follow-quick-edit",
      {
        organisation_ref_id: organisationId,
        ref_id: quickEditId,
        after: placeToGoOnFrom(request),
      },
      request.signal,
    );
  } catch (error) {
    handleLoaderApiError(error);
  }
}
