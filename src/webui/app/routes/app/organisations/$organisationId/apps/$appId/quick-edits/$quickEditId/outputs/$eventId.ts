import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { handleActionApiError } from "@octopon/core/infra/errors.server";
import { RefIdSchema } from "@octopon/core/infra/routes";
import type { LoaderFunctionArgs } from "react-router";
import { z } from "zod";

const ParamsSchema = z.object({
  organisationId: RefIdSchema,
  quickEditId: RefIdSchema,
  eventId: z.string(),
});

/** All of something long that came out of what the agent did. */
export async function loader({ request, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId, quickEditId, eventId } = ParamsSchema.parse(params);
    return await apiClient.useCase.loadQuickEditOutput({
      organisation_ref_id: organisationId,
      ref_id: quickEditId,
      event_id: eventId,
    });
  } catch (error) {
    return handleActionApiError(error);
  }
}
