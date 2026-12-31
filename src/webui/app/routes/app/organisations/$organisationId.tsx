import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { makeTrunkErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { handleLoaderApiError } from "@octopon/core/infra/errors.server";
import { RefIdSchema } from "@octopon/core/infra/routes";
import { standardShouldRevalidate } from "@octopon/core/infra/section-filters";
import type { StrataLabelInput } from "@octopon/core/infra/strata/strata-label";
import { saveLastOrganisation } from "@octopon/core/users/sub/organisation/last-organisation.server";
import type { LoadOrganisationResult } from "@octopon/webapi-client";
import type { LoaderFunctionArgs } from "react-router";
import { Outlet, data } from "react-router";
import { z } from "zod";

import { SERVICE_PROPERTIES } from "~/logic/config.server";

const ParamsSchema = z.object({ organisationId: RefIdSchema });

export const handle = {
  label: ({ loaderData }: StrataLabelInput) =>
    (loaderData as LoadOrganisationResult | undefined)?.organisation.name ??
    null,
};

export async function loader({ request, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId } = ParamsSchema.parse(params);
    const result = await apiClient.useCase.loadOrganisation({
      organisation_ref_id: organisationId,
    });
    return data(result, {
      headers: {
        "Set-Cookie": await saveLastOrganisation(
          organisationId,
          SERVICE_PROPERTIES.sessionCookieSecure,
        ),
      },
    });
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export const shouldRevalidate = standardShouldRevalidate;

/** What the pages of an organisation have in common: that somebody is in it. */
export default function Organisation() {
  return <Outlet />;
}

export const ErrorBoundary = makeTrunkErrorBoundary("Organisation", {
  notFound: () =>
    "There is no such organisation, or you are not in it. An owner of it can invite you.",
  error: () => "Something went wrong with opening the organisation.",
});
