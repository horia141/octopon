import type { LoaderFunctionArgs } from "react-router";

import { connectWithCode } from "~/routes/app/lifecycle/init/oauth.server";

export async function loader({ request }: LoaderFunctionArgs) {
  return await connectWithCode(request, "apple", (apiClient, args) =>
    apiClient.useCase.linkApple(args),
  );
}
