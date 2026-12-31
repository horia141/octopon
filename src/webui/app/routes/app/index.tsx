import { Button, Typography } from "@mui/material";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { makeRootErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { LifecyclePanel } from "@octopon/core/infra/component/layout/lifecycle-panel";
import { StandaloneContainer } from "@octopon/core/infra/component/layout/standalone-container";
import {
  ActionsPosition,
  SectionCard,
} from "@octopon/core/infra/component/section-card";
import { SmartAppBar } from "@octopon/core/infra/component/smart-appbar";
import { Title } from "@octopon/core/infra/component/title";
import type { LoaderFunctionArgs } from "react-router";
import { redirectDocument, useLoaderData } from "react-router";

import { logoutAndRedirectToLogin } from "~/routes/app/lifecycle/logout.server";

export async function loader({ request }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);
  const { user } = await apiClient.useCase.loadTopLevelInfo({});
  if (!user) {
    // Their session has expired, or their account is gone.
    throw await logoutAndRedirectToLogin(request);
  }
  if (!user.verified) {
    throw redirectDocument("/app/lifecycle/email-verification/verify");
  }

  return { name: user.name, emailAddress: user.email_address };
}

/** Who is signed in. It is here until there is an organisation to open. */
export default function App() {
  const { name, emailAddress } = useLoaderData<typeof loader>();

  return (
    <StandaloneContainer>
      <SmartAppBar>
        <Title />
      </SmartAppBar>

      <LifecyclePanel narrow>
        <SectionCard
          title="Signed in"
          actionsPosition={ActionsPosition.BELOW}
          actions={
            <Button
              variant="outlined"
              type="submit"
              formAction="/app/lifecycle/logout"
            >
              Sign out
            </Button>
          }
        >
          <Typography variant="h1">{name}</Typography>
          <Typography color="textSecondary">{emailAddress}</Typography>
        </SectionCard>
      </LifecyclePanel>
    </StandaloneContainer>
  );
}

export const ErrorBoundary = makeRootErrorBoundary({
  error: () => "Something went wrong with this page.",
});
