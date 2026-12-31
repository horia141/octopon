import { redirect } from "react-router";

/** There is only the app here. */
export async function loader() {
  return redirect("/app");
}
