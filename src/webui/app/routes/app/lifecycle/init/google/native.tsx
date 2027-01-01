import type { ActionFunctionArgs } from "react-router";

import { signInNatively } from "~/routes/app/lifecycle/init/oauth.server";

/** Signs in whom the phone asked for their Google account. */
export async function action({ request }: ActionFunctionArgs) {
  return await signInNatively(request, (apiClient, args) =>
    apiClient.useCase.initCreateUserOrLoginGoogleNative(args),
  );
}
