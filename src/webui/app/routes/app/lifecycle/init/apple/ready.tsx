import { getGuestApiClient } from "@octopon/core/infra/api-clients.server";
import type { ActionFunctionArgs } from "react-router";
import { parseForm } from "zodix";

import { AnswerSchema, goOn } from "~/routes/app/lifecycle/init/oauth.server";

// Apple posts a form to it, from its own site. No other page of ours takes that:
// see `refuse-cross-site-actions.ts`.
export async function action({ request }: ActionFunctionArgs) {
  const answer = await parseForm(request, AnswerSchema);
  const apiClient = await getGuestApiClient(request);

  return await goOn(answer, () =>
    apiClient.useCase.checkAppleSignIn({ state: answer.state }),
  );
}
