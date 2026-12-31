import { getGuestApiClient } from "@octopon/core/infra/api-clients.server";
import type { LoaderFunctionArgs } from "react-router";
import { parseQuery } from "zodix";

import { AnswerSchema, goOn } from "~/routes/app/lifecycle/init/oauth.server";

export async function loader({ request }: LoaderFunctionArgs) {
  const answer = parseQuery(request, AnswerSchema);
  const apiClient = await getGuestApiClient(request);

  return await goOn(answer, () =>
    apiClient.useCase.checkGoogleSignIn({ state: answer.state }),
  );
}
