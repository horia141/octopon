import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { ConfirmDialog } from "@octopon/core/infra/component/confirm-dialog";
import { makeLeafErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { GlobalError } from "@octopon/core/infra/component/errors";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { ReadOnlyField } from "@octopon/core/infra/component/read-only-field";
import {
  ButtonSingle,
  SectionActions,
} from "@octopon/core/infra/component/section-actions";
import { SectionCard } from "@octopon/core/infra/component/section-card";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import {
  handleActionApiError,
  handleLoaderApiError,
} from "@octopon/core/infra/errors.server";
import { ADMIN_PATH, RefIdSchema } from "@octopon/core/infra/routes";
import type { StrataLabelInput } from "@octopon/core/infra/strata/strata-label";
import { authMethodName } from "@octopon/core/users/auth-method";
import { userRoleName } from "@octopon/core/users/user-role";
import { UserRole } from "@octopon/webapi-client";
import type { AdminLoadUserResult } from "@octopon/webapi-client";
import { useState } from "react";
import type { ActionFunctionArgs, LoaderFunctionArgs } from "react-router";
import {
  redirect,
  useActionData,
  useLoaderData,
  useNavigation,
} from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

const ParamsSchema = z.object({ userId: RefIdSchema });

const UserFormSchema = z.object({ intent: z.enum(["promote", "remove"]) });

export const handle = {
  displayType: DisplayType.LEAF,
  label: ({ loaderData }: StrataLabelInput) =>
    (loaderData as AdminLoadUserResult | undefined)?.user.name ?? "User",
};

export async function loader({ request, params }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { userId } = ParamsSchema.parse(params);
    return await apiClient.useCase.adminLoadUser({ ref_id: userId });
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export async function action({ request, params }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const { userId } = ParamsSchema.parse(params);
    const { intent } = await parseForm(request, UserFormSchema);

    switch (intent) {
      case "promote":
        await apiClient.useCase.promoteToAdmin({ ref_id: userId });
        return redirect(`${ADMIN_PATH}/${userId}`);

      case "remove":
        await apiClient.useCase.adminRemoveUser({ ref_id: userId });
        return redirect(ADMIN_PATH);
    }
  } catch (error) {
    return handleActionApiError(error);
  }
}

/** Somebody with an account, who can be the admin who looks. */
export default function AdminUser() {
  const { user, auth_methods } = useLoaderData<typeof loader>();
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const inputsEnabled = navigation.state === "idle";
  const [asksFor, setAsksFor] = useState<"promote" | "remove" | null>(null);

  return (
    <EntityPanel
      kind="leaf"
      key={user.ref_id}
      fakeKey={`admin/${user.ref_id}`}
      returnLocation={ADMIN_PATH}
      inputsEnabled={inputsEnabled}
    >
      <GlobalError actionResult={actionData} />

      <SectionCard
        title={user.name}
        actions={
          // There is nothing to do about an admin.
          user.role === UserRole.ADMIN ? undefined : (
            <SectionActions
              id="admin-user"
              inputsEnabled={inputsEnabled}
              actions={[
                ButtonSingle({
                  text: "Make an admin",
                  onClick: () => setAsksFor("promote"),
                }),
                ButtonSingle({
                  text: "Remove",
                  onClick: () => setAsksFor("remove"),
                }),
              ]}
            />
          )
        }
      >
        <ReadOnlyField id="user-name" label="Name" value={user.name} />
        <ReadOnlyField
          id="user-email-address"
          label="Email address"
          value={user.email_address}
        />
        <ReadOnlyField
          id="user-verified"
          label="Address verified"
          value={user.verified ? "Yes" : "No"}
        />
        <ReadOnlyField
          id="user-sign-up-method"
          label="Signed up with"
          value={authMethodName(user.auth_sign_up_method)}
        />
        <ReadOnlyField
          id="user-auth-methods"
          label="Signs in with"
          value={auth_methods.map(authMethodName).join(", ")}
        />
        <ReadOnlyField
          id="user-role"
          label="Role"
          value={userRoleName(user.role)}
        />
        <ReadOnlyField
          id="user-organisations"
          label="Organisations"
          value={String(user.organisation_count)}
        />

        <ConfirmDialog
          open={asksFor === "promote"}
          onClose={() => setAsksFor(null)}
          title={`Make ${user.name} an admin?`}
          confirm="Make an admin"
          intent="promote"
        >
          They can see and remove the users of this instance then. There is no
          way back: an admin cannot be removed, cannot become a standard user
          again, and cannot close their account.
        </ConfirmDialog>
        <ConfirmDialog
          open={asksFor === "remove"}
          onClose={() => setAsksFor(null)}
          title={`Remove ${user.name}?`}
          confirm="Remove"
          intent="remove"
        >
          This closes their account. There is no way back, and nobody can sign
          up with {user.email_address} again. Organisations where nobody else is
          are gone too. Where they are the only owner, the member who joined
          first becomes the owner.
        </ConfirmDialog>
      </SectionCard>
    </EntityPanel>
  );
}

export const ErrorBoundary = makeLeafErrorBoundary(() => ADMIN_PATH, {
  notFound: () => "There is no such user. Their account may be closed.",
  error: () => "Something went wrong with opening the user.",
});
