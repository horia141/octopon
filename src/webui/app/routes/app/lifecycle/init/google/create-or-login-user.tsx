import type { LoaderFunctionArgs } from "react-router";

import { signInWithCode } from "~/routes/app/lifecycle/init/oauth.server";

export async function loader({ request }: LoaderFunctionArgs) {
  return await signInWithCode(request, "google", (apiClient, args) =>
    apiClient.useCase.initCreateUserOrLoginGoogle(args),
  );
}
