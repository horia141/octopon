import type { LoaderFunctionArgs } from "react-router";

import { signInWithCode } from "~/routes/app/lifecycle/init/oauth.server";

export async function loader({ request }: LoaderFunctionArgs) {
  const user = new URL(request.url).searchParams.get("user");

  return await signInWithCode(request, "apple", (apiClient, args) =>
    apiClient.useCase.initCreateUserOrLoginApple({
      ...args,
      apple_user_json: user,
    }),
  );
}
