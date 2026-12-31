import { organisationHome } from "@octopon/core/infra/routes";
import type { LoaderFunctionArgs } from "react-router";
import { redirect } from "react-router";
import { z } from "zod";
import { parseParams } from "zodix";

const ParamsSchema = z.object({ organisationId: z.string() });

/** An organisation has no page of its own. It opens on its apps. */
export function loader({ params }: LoaderFunctionArgs) {
  const { organisationId } = parseParams(params, ParamsSchema);
  return redirect(organisationHome(organisationId));
}
