import type { ActionFunctionArgs } from "react-router";
import { redirect } from "react-router";

import { logoutAndRedirectToLogin } from "~/routes/app/lifecycle/logout.server";

// Signing out is a post. A link here signs no one out: another site could
// otherwise sign a person out with one.
export async function loader() {
  return redirect("/app");
}

export async function action({ request }: ActionFunctionArgs) {
  return logoutAndRedirectToLogin(request);
}
