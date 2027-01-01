import { Button, Typography } from "@mui/material";
import { momentOf } from "@octopon/core/common/timestamp";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import {
  EntityCard,
  EntityLink,
} from "@octopon/core/infra/component/entity-card";
import { makeLeafErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { NestedOutlet } from "@octopon/core/infra/component/layout/nested-outlet";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import { useSectionFilters } from "@octopon/core/infra/component/use-section-filter";
import { handleLoaderApiError } from "@octopon/core/infra/errors.server";
import { RefIdSchema, appHistory, appPath } from "@octopon/core/infra/routes";
import {
  readSectionFilters,
  standardShouldRevalidate,
} from "@octopon/core/infra/section-filters";
import type { StrataHandle } from "@octopon/core/infra/strata/strata-handle";
import { TopLevelInfoContext } from "@octopon/core/infra/top-level-context";
import { useContext } from "react";
import type {
  LoaderFunctionArgs,
  ShouldRevalidateFunctionArgs,
} from "react-router";
import { useLoaderData } from "react-router";
import { z } from "zod";

const ParamsSchema = z.object({
  organisationId: RefIdSchema,
  appId: RefIdSchema,
});

const AT_ONCE = 100;

// How many of them are shown. There can be very many.
const FILTERS = z.object({
  show: z
    .string()
    .regex(/^[1-9]\d{0,5}$/)
    .default(String(AT_ONCE)),
});

export const handle = {
  displayType: DisplayType.LEAF,
  label: "History",
  strata: { size: "M" } satisfies StrataHandle,
};

export async function loader({ request, url, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { organisationId, appId } = ParamsSchema.parse(params);
    const { changes, has_more: hasMore } =
      await apiClient.useCase.findAppChanges({
        organisation_ref_id: organisationId,
        app_ref_id: appId,
        limit: shownAt(url),
      });
    return { organisationId, appId, changes, hasMore };
  } catch (error) {
    handleLoaderApiError(error);
  }
}

function shownAt(url: URL): number {
  return Number(readSectionFilters(url.searchParams, "history", FILTERS).show);
}

/** The server has the older ones, so showing more of them asks it again. */
export function shouldRevalidate(args: ShouldRevalidateFunctionArgs) {
  return (
    shownAt(args.currentUrl) !== shownAt(args.nextUrl) ||
    standardShouldRevalidate(args)
  );
}

/** The changes to an app, with the newest first. */
export default function AppHistory() {
  const { organisationId, appId, changes, hasMore } =
    useLoaderData<typeof loader>();
  const { user } = useContext(TopLevelInfoContext);
  const [{ show }, setFilters] = useSectionFilters("history", FILTERS);

  return (
    <EntityPanel
      kind="leaf"
      key={appId}
      fakeKey={`apps/${appId}/history`}
      showPosition={false}
      selectionFollowsPage={true}
      returnLocation={appPath(organisationId, appId)}
      inputsEnabled={true}
    >
      <div>
        {changes.map((change) => (
          <EntityCard key={change.id}>
            <EntityLink to={appHistory(organisationId, appId, change.id)}>
              <span>
                {change.title}
                <Typography
                  component="span"
                  variant="caption"
                  sx={{ display: "block" }}
                >
                  {change.author}, {momentOf(change.made_at, user.timezone)}
                </Typography>
              </span>
            </EntityLink>
          </EntityCard>
        ))}
      </div>

      {hasMore && (
        <Button
          onClick={() => setFilters({ show: String(Number(show) + AT_ONCE) })}
        >
          Show older ones
        </Button>
      )}

      <NestedOutlet />
    </EntityPanel>
  );
}

export const ErrorBoundary = makeLeafErrorBoundary(
  ({ organisationId, appId }) =>
    appPath(organisationId as string, appId as string),
  {
    notFound: () => "There is no such app, or it is not ready.",
    error: () => "Something went wrong with opening the history.",
  },
);
