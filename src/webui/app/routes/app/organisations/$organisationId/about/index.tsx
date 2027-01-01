import { organisationProperties } from "@octopon/core/infra/routes";
import type { LoaderFunctionArgs } from "react-router";
import { redirect } from "react-router";
import { z } from "zod";
import { parseParams } from "zodix";

const ParamsSchema = z.object({ organisationId: z.string() });

/** The places about an organisation open on the first of them. */
export function loader({ params }: LoaderFunctionArgs) {
  const { organisationId } = parseParams(params, ParamsSchema);
  return redirect(organisationProperties(organisationId));
}
