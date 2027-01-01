import type { ActionFunctionArgs } from "react-router";

import { connectNatively } from "~/routes/app/lifecycle/init/oauth.server";

/** Connects the Google account that the phone asked for. */
export async function action({ request }: ActionFunctionArgs) {
  return await connectNatively(request, (apiClient, args) =>
    apiClient.useCase.linkGoogleNative(args),
  );
}
