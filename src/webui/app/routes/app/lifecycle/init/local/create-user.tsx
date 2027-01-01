import { getGuestApiClient } from "@octopon/core/infra/api-clients.server";
import { makeRootErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { GlobalError } from "@octopon/core/infra/component/errors";
import { LifecyclePanel } from "@octopon/core/infra/component/layout/lifecycle-panel";
import { StandaloneContainer } from "@octopon/core/infra/component/layout/standalone-container";
import {
  ActionSingle,
  NavSingle,
  SectionActions,
} from "@octopon/core/infra/component/section-actions";
import {
  ActionsPosition,
  SectionCard,
} from "@octopon/core/infra/component/section-card";
import { SmartAppBar } from "@octopon/core/infra/component/smart-appbar";
import { Title } from "@octopon/core/infra/component/title";
import { handleActionApiError } from "@octopon/core/infra/errors.server";
import { OauthProviderButtons } from "@octopon/core/users/component/oauth-provider-buttons";
import { SignUpFields } from "@octopon/core/users/component/sign-up-fields";
import { SHOW_RECOVERY_TOKEN_PATH } from "@octopon/core/users/recovery-token.server";
import type { ActionFunctionArgs, LoaderFunctionArgs } from "react-router";
import { redirectDocument, useActionData, useNavigation } from "react-router";
import { parseForm } from "zodix";

import { useOauthProviderButtonProps } from "~/logic/native-sign-in";
import {
  SignUpFormSchema,
  signUp,
} from "~/routes/app/lifecycle/init/local/sign-up.server";

export async function loader({ request }: LoaderFunctionArgs) {
  const apiClient = await getGuestApiClient(request);
  const result = await apiClient.useCase.loadTopLevelInfo({});
  if (result.user) {
    return redirectDocument("/app");
  }

  return null;
}

export async function action({ request }: ActionFunctionArgs) {
  const form = await parseForm(request, SignUpFormSchema);

  try {
    const { headers } = await signUp(request, form);
    return redirectDocument(SHOW_RECOVERY_TOKEN_PATH, { headers });
  } catch (error) {
    return handleActionApiError(error);
  }
}

export default function InitCreateUser() {
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const oauthButtonProps = useOauthProviderButtonProps();
  const inputsEnabled = navigation.state === "idle";

  return (
    <StandaloneContainer>
      <SmartAppBar>
        <Title />
      </SmartAppBar>

      <LifecyclePanel narrow>
        <GlobalError actionResult={actionData} />
        <SectionCard
          title="Sign up"
          actionsPosition={ActionsPosition.BELOW}
          actions={
            <SectionActions
              id="sign-up"
              inputsEnabled={inputsEnabled}
              actions={[
                ActionSingle({
                  text: "Sign up",
                  value: "sign-up",
                  highlight: true,
                }),
                NavSingle({
                  text: "Sign in",
                  link: "/app/lifecycle/login/local/login",
                }),
              ]}
            />
          }
        >
          <SignUpFields
            inputsEnabled={inputsEnabled}
            actionResult={actionData}
          />
        </SectionCard>
        <OauthProviderButtons inviteId={null} {...oauthButtonProps} />
      </LifecyclePanel>
    </StandaloneContainer>
  );
}

export const ErrorBoundary = makeRootErrorBoundary({
  error: () => "Something went wrong with signing up. Please try again.",
});
