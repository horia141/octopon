import type { ActionFunctionArgs } from "react-router";

import { signInNatively } from "~/routes/app/lifecycle/init/oauth.server";

/** Signs in whom the phone asked for their Apple account. */
export async function action({ request }: ActionFunctionArgs) {
  return await signInNatively(request, (apiClient, args, user) =>
    apiClient.useCase.initCreateUserOrLoginAppleNative({
      ...args,
      apple_user_json: user,
    }),
  );
}
