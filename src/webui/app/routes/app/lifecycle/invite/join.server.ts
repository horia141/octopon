import { ApiError } from "@octopon/webapi-client";
import type { ApiClient, EntityId } from "@octopon/webapi-client";

/**
 * Uses the invite that somebody signed up with. Returns the organisation that
 * they are in now, or null if that did not work.
 *
 * They have an account by then, and the invite may still work. So what is wrong
 * is for the page of the invite to say, and no reason to fail here.
 */
export async function joinAfterSigningUp(
  apiClient: ApiClient,
  inviteId: string,
): Promise<EntityId | null> {
  try {
    const result = await apiClient.useCase.acceptInvite({
      external_id: inviteId,
    });
    return result.organisation_ref_id;
  } catch (error) {
    if (error instanceof ApiError) {
      return null;
    }
    throw error;
  }
}
