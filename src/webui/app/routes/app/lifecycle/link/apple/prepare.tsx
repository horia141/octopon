import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { handleLoaderApiError } from "@octopon/core/infra/errors.server";
import type { LoaderFunctionArgs } from "react-router";

import { leave, urlsToConnect } from "~/routes/app/lifecycle/init/oauth.server";

export async function loader({ request }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    return await leave(
      "apple",
      await apiClient.useCase.startAppleSignIn(urlsToConnect("apple")),
    );
  } catch (error) {
    handleLoaderApiError(error);
  }
}
