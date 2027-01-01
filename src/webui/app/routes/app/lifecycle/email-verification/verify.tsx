import {
  FormControl,
  InputLabel,
  OutlinedInput,
  Typography,
} from "@mui/material";
import {
  aGlobalError,
  isNoErrorSomeData,
  noErrorSomeData,
  type SomeErrorNoData,
  validationErrorToUIErrorInfo,
} from "@octopon/core/infra/action-result";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { makeRootErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { FieldError, GlobalError } from "@octopon/core/infra/component/errors";
import { LifecyclePanel } from "@octopon/core/infra/component/layout/lifecycle-panel";
import { StandaloneContainer } from "@octopon/core/infra/component/layout/standalone-container";
import {
  ActionSingle,
  SectionActions,
} from "@octopon/core/infra/component/section-actions";
import {
  ActionsPosition,
  SectionCard,
} from "@octopon/core/infra/component/section-card";
import { SmartAppBar } from "@octopon/core/infra/component/smart-appbar";
import { Title } from "@octopon/core/infra/component/title";
import { handleActionApiError } from "@octopon/core/infra/errors.server";
import { organisationHome } from "@octopon/core/infra/routes";
import {
  afterTheWay,
  inviteOnTheWay,
} from "@octopon/core/users/sub/organisation/sub/invite/link";
import { ApiError } from "@octopon/webapi-client";
import { StatusCodes } from "http-status-codes";
import type { ActionFunctionArgs, LoaderFunctionArgs } from "react-router";
import {
  redirectDocument,
  useActionData,
  useLoaderData,
  useNavigation,
} from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

import { joinAfterSigningUp } from "~/routes/app/lifecycle/invite/join.server";
import { logoutAndRedirect } from "~/routes/app/lifecycle/logout.server";

const VerifyEmailFormSchema = z.discriminatedUnion("intent", [
  z.object({ intent: z.literal("verify"), code: z.string() }),
  z.object({ intent: z.literal("resend") }),
  z.object({ intent: z.literal("sign-out") }),
]);

type VerifyActionError = SomeErrorNoData & {
  needsNewCode?: boolean;
  resendRateLimited?: boolean;
};

export async function loader({ request }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);
  const { user } = await apiClient.useCase.loadTopLevelInfo({});
  if (!user) {
    // Their session has expired, or their account is gone.
    throw await logoutAndRedirect(request);
  }
  if (user.verified) {
    throw redirectDocument(afterTheWay(inviteOnTheWay(request.url)));
  }

  return { emailAddress: user.email_address };
}

export async function action({ request }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);
  const form = await parseForm(request, VerifyEmailFormSchema);

  try {
    switch (form.intent) {
      case "sign-out":
        // The way out for whoever mistyped their address, and gets no code.
        return await logoutAndRedirect(request);

      case "resend":
        await apiClient.useCase.createEmailVerificationAttempt({});
        return noErrorSomeData({ codeResent: true });

      case "verify": {
        const result = await apiClient.useCase.verifyEmailVerificationAttempt({
          code: form.code.trim(),
        });

        if (result.verified) {
          const inviteId = inviteOnTheWay(request.url);
          const organisationId =
            inviteId === null
              ? null
              : await joinAfterSigningUp(apiClient, inviteId);
          return redirectDocument(
            organisationId === null
              ? afterTheWay(inviteId)
              : organisationHome(organisationId),
          );
        }

        if (result.needs_new_code) {
          return {
            ...aGlobalError(
              "The code was wrong too many times. Please ask for a new one.",
            ),
            needsNewCode: true,
          } satisfies VerifyActionError;
        }

        return aGlobalError("The code is wrong.");
      }
    }
  } catch (error) {
    if (error instanceof ApiError) {
      switch (error.status) {
        case StatusCodes.UNAUTHORIZED:
          return await logoutAndRedirect(request);

        case StatusCodes.TOO_MANY_REQUESTS:
          return {
            ...validationErrorToUIErrorInfo(error.body),
            resendRateLimited: true,
          } satisfies VerifyActionError;

        case StatusCodes.BAD_GATEWAY:
          return validationErrorToUIErrorInfo(error.body);
      }
    }

    return handleActionApiError(error);
  }
}

export default function EmailVerificationVerify() {
  const { emailAddress } = useLoaderData<typeof loader>();
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const inputsEnabled = navigation.state === "idle";

  const codeResent = actionData !== undefined && isNoErrorSomeData(actionData);
  const failure: VerifyActionError | undefined =
    actionData?.theType === "some-error-no-data" ? actionData : undefined;
  const needsNewCode = failure?.needsNewCode === true;
  const codeEnabled = inputsEnabled && !needsNewCode;

  return (
    <StandaloneContainer>
      <SmartAppBar>
        <Title />
      </SmartAppBar>

      <LifecyclePanel narrow>
        <GlobalError actionResult={actionData} />
        <SectionCard
          title="Verify your email address"
          actionsPosition={ActionsPosition.BELOW}
          actions={
            <SectionActions
              id="verify-email"
              inputsEnabled={inputsEnabled}
              actions={[
                ActionSingle({
                  text: "Verify",
                  value: "verify",
                  highlight: !needsNewCode,
                  disabled: needsNewCode,
                }),
                ActionSingle({
                  text: "Send a new code",
                  value: "resend",
                  highlight: needsNewCode,
                  disabled: failure?.resendRateLimited,
                }),
                ActionSingle({ text: "Sign out", value: "sign-out" }),
              ]}
            />
          }
        >
          <Typography>
            Enter the code that we sent to <strong>{emailAddress}</strong>.
          </Typography>

          {codeResent && (
            <Typography role="status" sx={{ color: "success.main" }}>
              A new code is on its way.
            </Typography>
          )}

          <FormControl fullWidth>
            <InputLabel htmlFor="code">Code</InputLabel>
            <OutlinedInput
              id="code"
              label="Code"
              name="code"
              type="text"
              inputMode="numeric"
              autoComplete="one-time-code"
              readOnly={!codeEnabled}
              disabled={!codeEnabled}
              defaultValue=""
            />
            <FieldError actionResult={actionData} fieldName="/code" />
          </FormControl>
        </SectionCard>
      </LifecyclePanel>
    </StandaloneContainer>
  );
}

export const ErrorBoundary = makeRootErrorBoundary({
  error: () =>
    "Something went wrong with verifying your email address. Please try again.",
});
