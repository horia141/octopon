import { Chip, Stack } from "@mui/material";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import {
  EntityCard,
  EntityLink,
} from "@octopon/core/infra/component/entity-card";
import { makeTrunkErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { NestedOutlet } from "@octopon/core/infra/component/layout/nested-outlet";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import { handleLoaderApiError } from "@octopon/core/infra/errors.server";
import { ADMIN_PATH } from "@octopon/core/infra/routes";
import type { StrataHandle } from "@octopon/core/infra/strata/strata-handle";
import { TopLevelInfoContext } from "@octopon/core/infra/top-level-context";
import { userRoleName } from "@octopon/core/users/user-role";
import { UserRole } from "@octopon/webapi-client";
import { useContext } from "react";
import type { LoaderFunctionArgs } from "react-router";
import { useLoaderData } from "react-router";

export const handle = {
  displayType: DisplayType.TRUNK,
  label: "Admin",
  strata: { size: "M" } satisfies StrataHandle,
};

export async function loader({ request }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    return await apiClient.useCase.adminFindUsers({});
  } catch (error) {
    // For somebody who is not an admin there is no such page.
    handleLoaderApiError(error);
  }
}

/** Everybody with an account on the instance, for its admins. */
export default function Admin() {
  const { users } = useLoaderData<typeof loader>();
  const { user: me } = useContext(TopLevelInfoContext);

  return (
    <EntityPanel kind="trunk" title="Users" count={users.length}>
      <div>
        {users.map((user) => (
          <EntityCard key={user.ref_id} entityId={`user-${user.ref_id}`}>
            <EntityLink to={`${ADMIN_PATH}/${user.ref_id}`}>
              <span>
                {user.name} ({user.email_address})
              </span>
              <Stack direction="row" spacing={0.5} sx={{ marginLeft: "auto" }}>
                {user.ref_id === me.ref_id && (
                  <Chip size="small" color="primary" label="You" />
                )}
                {!user.verified && <Chip size="small" label="Not verified" />}
                {user.role === UserRole.ADMIN && (
                  <Chip size="small" label={userRoleName(user.role)} />
                )}
              </Stack>
            </EntityLink>
          </EntityCard>
        ))}
      </div>

      <NestedOutlet />
    </EntityPanel>
  );
}

export const ErrorBoundary = makeTrunkErrorBoundary("Admin", {
  notFound: () => "There is no such page.",
  error: () => "Something went wrong with finding the users.",
});
