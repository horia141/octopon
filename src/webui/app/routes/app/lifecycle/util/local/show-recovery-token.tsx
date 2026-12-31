import { Typography } from "@mui/material";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { makeRootErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { LifecyclePanel } from "@octopon/core/infra/component/layout/lifecycle-panel";
import { StandaloneContainer } from "@octopon/core/infra/component/layout/standalone-container";
import {
  ButtonSingle,
  NavSingle,
  SectionActions,
} from "@octopon/core/infra/component/section-actions";
import {
  ActionsPosition,
  SectionCard,
} from "@octopon/core/infra/component/section-card";
import { SmartAppBar } from "@octopon/core/infra/component/smart-appbar";
import { strataFonts } from "@octopon/core/infra/component/strata-tokens";
import { Title } from "@octopon/core/infra/component/title";
import { loadRecoveryToken } from "@octopon/core/users/recovery-token.server";
import {
  afterTheWay,
  inviteOnTheWay,
} from "@octopon/core/users/sub/organisation/sub/invite/link";
import { useState } from "react";
import type { LoaderFunctionArgs } from "react-router";
import { redirect, useLoaderData } from "react-router";

export async function loader({ request }: LoaderFunctionArgs) {
  // It is for whoever just signed up or got a new password, who is signed in.
  await getLoggedInApiClient(request);

  const next = afterTheWay(inviteOnTheWay(request.url));
  const recoveryToken = await loadRecoveryToken(request.headers.get("Cookie"));
  if (recoveryToken === null) {
    // Shown already and gone, or never made: there is nothing to show.
    return redirect(next);
  }

  return { recoveryToken, next };
}

export default function ShowRecoveryToken() {
  const { recoveryToken, next } = useLoaderData<typeof loader>();
  const [hasCopied, setHasCopied] = useState(false);

  async function copyToClipboard() {
    await navigator.clipboard.writeText(recoveryToken);
    setHasCopied(true);
  }

  return (
    <StandaloneContainer>
      <SmartAppBar>
        <Title />
      </SmartAppBar>

      <LifecyclePanel narrow>
        <SectionCard
          title="Your recovery token"
          actionsPosition={ActionsPosition.BELOW}
          actions={
            <SectionActions
              id="recovery-token"
              inputsEnabled={true}
              actions={[
                ButtonSingle({
                  text: hasCopied ? "Copied" : "Copy",
                  onClick: copyToClipboard,
                  disabled: hasCopied,
                  highlight: true,
                }),
                NavSingle({ text: "Continue", link: next }),
              ]}
            />
          }
        >
          <Typography>
            If you forget your password, this is what lets you choose a new one.
            Keep it somewhere safe: we cannot show it to you again.
          </Typography>
          <Typography
            component="code"
            sx={{
              padding: "0.5rem",
              textAlign: "center",
              overflowWrap: "anywhere",
              fontFamily: strataFonts.mono,
              border: 1,
              borderColor: "divider",
            }}
          >
            {recoveryToken}
          </Typography>
        </SectionCard>
      </LifecyclePanel>
    </StandaloneContainer>
  );
}

export const ErrorBoundary = makeRootErrorBoundary({
  error: () =>
    "Something went wrong with showing your recovery token. Please try again.",
});
