import {
  Autocomplete,
  FormControlLabel,
  MenuItem,
  Select,
  Switch,
  TextField,
  Typography,
} from "@mui/material";
import { allTimezones } from "@octopon/core/common/timezone";
import { noErrorNoData } from "@octopon/core/infra/action-result";
import { getLoggedInApiClient } from "@octopon/core/infra/api-clients.server";
import { ConfirmDialog } from "@octopon/core/infra/component/confirm-dialog";
import { makeTrunkErrorBoundary } from "@octopon/core/infra/component/error-boundary";
import { GlobalError } from "@octopon/core/infra/component/errors";
import { InlineRowField } from "@octopon/core/infra/component/inline-row";
import {
  InlineTextRow,
  needsText,
} from "@octopon/core/infra/component/inline-text-row";
import { EntityPanel } from "@octopon/core/infra/component/layout/entity-panel";
import { ReadOnlyField } from "@octopon/core/infra/component/read-only-field";
import {
  ButtonSingle,
  SectionActions,
} from "@octopon/core/infra/component/section-actions";
import {
  ActionsPosition,
  SectionCard,
} from "@octopon/core/infra/component/section-card";
import { useInlineRow } from "@octopon/core/infra/component/use-inline-row";
import { DisplayType } from "@octopon/core/infra/component/use-nested-entities";
import {
  handleActionApiError,
  handleLoaderApiError,
} from "@octopon/core/infra/errors.server";
import { ACCOUNT_PATH } from "@octopon/core/infra/routes";
import { standardShouldRevalidate } from "@octopon/core/infra/section-filters";
import type { StrataHandle } from "@octopon/core/infra/strata/strata-handle";
import { authMethodName } from "@octopon/core/users/auth-method";
import { ColorScheme, UserRole } from "@octopon/webapi-client";
import { useMemo, useState } from "react";
import type { ActionFunctionArgs, LoaderFunctionArgs } from "react-router";
import { useActionData, useLoaderData, useNavigation } from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

import { logoutAndRedirect } from "~/routes/app/lifecycle/logout.server";

const KEEP = { should_change: false } as const;

const AccountFormSchema = z.union([
  // The rows that save themselves. The menu sends the last one too.
  z.object({
    intent: z.literal("row"),
    row: z.literal("name"),
    name: z.string(),
  }),
  z.object({
    intent: z.literal("row"),
    row: z.literal("timezone"),
    timezone: z.string(),
  }),
  z.object({
    intent: z.literal("row"),
    row: z.literal("color-scheme"),
    colorScheme: z.nativeEnum(ColorScheme),
  }),
  z.object({
    intent: z.literal("row"),
    row: z.literal("expanded-rail"),
    useExpandedRail: z.enum(["true", "false"]),
  }),
  z.object({ intent: z.literal("close-account") }),
]);

export const handle = {
  displayType: DisplayType.TRUNK,
  label: "Account",
  strata: { size: "M" } satisfies StrataHandle,
};

export async function loader({ request }: LoaderFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const [user, { web_ui_settings }] = await Promise.all([
      apiClient.useCase.loadUser({}),
      apiClient.useCase.loadWebUiSettings({}),
    ]);
    return { ...user, web_ui_settings };
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export async function action({ request }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);

  try {
    const form = await parseForm(request, AccountFormSchema);
    if (form.intent === "close-account") {
      await apiClient.useCase.closeAccount({});
      return await logoutAndRedirect(request);
    }

    switch (form.row) {
      case "name":
        await apiClient.useCase.updateUser({
          name: { should_change: true, value: form.name },
          timezone: KEEP,
        });
        break;
      case "timezone":
        await apiClient.useCase.updateUser({
          name: KEEP,
          timezone: { should_change: true, value: form.timezone },
        });
        break;
      case "color-scheme":
        await apiClient.useCase.updateWebUiSettings({
          color_scheme: { should_change: true, value: form.colorScheme },
          use_expanded_rail: KEEP,
        });
        break;
      case "expanded-rail":
        await apiClient.useCase.updateWebUiSettings({
          color_scheme: KEEP,
          use_expanded_rail: {
            should_change: true,
            value: form.useExpandedRail === "true",
          },
        });
        break;
    }
    return noErrorNoData();
  } catch (error) {
    return handleActionApiError(error);
  }
}

export const shouldRevalidate = standardShouldRevalidate;

/** Names, as in "Looms, Engines". */
function namesOf(organisations: readonly { name: string }[]): string {
  return organisations.map(({ name }) => name).join(", ");
}

/** What somebody looks after about themselves. */
export default function Account() {
  const {
    user,
    auth_methods,
    web_ui_settings,
    organisations_that_go,
    organisations_without_owner,
  } = useLoaderData<typeof loader>();
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const inputsEnabled = navigation.state === "idle";
  const canClose =
    user.role !== UserRole.ADMIN && organisations_without_owner.length === 0;
  const [asksToClose, setAsksToClose] = useState(false);

  const timezone = useInlineRow({
    action: ACCOUNT_PATH,
    row: "timezone",
    saved: user.timezone,
    toFields: (value: string) => ({ timezone: value }),
  });
  const timezones = useMemo(() => allTimezones(user.timezone), [user.timezone]);
  const colorScheme = useInlineRow({
    action: ACCOUNT_PATH,
    row: "color-scheme",
    saved: web_ui_settings.color_scheme,
    toFields: (value: ColorScheme) => ({ colorScheme: value }),
  });
  const expandedRail = useInlineRow({
    action: ACCOUNT_PATH,
    row: "expanded-rail",
    saved: web_ui_settings.use_expanded_rail,
    toFields: (value: boolean) => ({ useExpandedRail: String(value) }),
  });

  return (
    <EntityPanel kind="trunk" title="Account">
      <SectionCard title="Profile">
        <ReadOnlyField
          id="account-email-address"
          label="Email address"
          value={user.email_address}
        />
        <InlineTextRow
          action={ACCOUNT_PATH}
          row="name"
          field="name"
          label="Name"
          saved={user.name}
          inputsEnabled={inputsEnabled}
          validate={needsText("You need a name")}
          maxLength={100}
        />
        <InlineRowField id="timezone" label="Timezone" row={timezone}>
          <Autocomplete
            options={timezones}
            value={timezone.value}
            onChange={(_event, value) => timezone.commit(value)}
            disableClearable
            disabled={!inputsEnabled}
            renderInput={(params) => (
              <TextField
                {...params}
                slotProps={{
                  ...params.slotProps,
                  htmlInput: {
                    ...params.slotProps.htmlInput,
                    "aria-label": "Timezone",
                  },
                }}
              />
            )}
          />
        </InlineRowField>
      </SectionCard>

      <SectionCard title="Ways to sign in" lends={false}>
        <ReadOnlyField
          id="account-sign-up-method"
          label="Signed up with"
          value={authMethodName(user.auth_sign_up_method)}
        />
        <ReadOnlyField
          id="account-auth-methods"
          label="Signs in with"
          value={auth_methods.map(authMethodName).join(", ")}
        />
      </SectionCard>

      <SectionCard title="Appearance" lends={false}>
        <InlineRowField id="color-scheme" label="Colors" row={colorScheme}>
          <Select
            fullWidth
            value={colorScheme.value}
            onChange={(event) => colorScheme.commit(event.target.value)}
            disabled={!inputsEnabled}
            inputProps={{ "aria-label": "Colors" }}
          >
            <MenuItem value={ColorScheme.SYSTEM}>Same as the device</MenuItem>
            <MenuItem value={ColorScheme.LIGHT}>Light</MenuItem>
            <MenuItem value={ColorScheme.DARK}>Dark</MenuItem>
          </Select>
        </InlineRowField>
        <InlineRowField id="expanded-rail" label="Menu" row={expandedRail}>
          <FormControlLabel
            control={
              <Switch
                checked={expandedRail.value}
                onChange={(event) => expandedRail.commit(event.target.checked)}
                disabled={!inputsEnabled}
              />
            }
            label="Show words next to the icons, where there is room"
          />
        </InlineRowField>
      </SectionCard>

      <SectionCard
        title="Close the account"
        lends={false}
        actionsPosition={ActionsPosition.BELOW}
        actions={
          canClose ? (
            <SectionActions
              id="close-account"
              inputsEnabled={inputsEnabled}
              actions={[
                ButtonSingle({
                  text: "Close the account…",
                  onClick: () => setAsksToClose(true),
                }),
              ]}
            />
          ) : undefined
        }
      >
        <GlobalError actionResult={actionData} />
        {user.role === UserRole.ADMIN ? (
          <Typography>
            You are an admin of this instance, and an admin cannot close their
            account.
          </Typography>
        ) : organisations_without_owner.length > 0 ? (
          <Typography>
            You are the only owner in {namesOf(organisations_without_owner)},
            and others are there too. To close your account, make one of them an
            owner first.
          </Typography>
        ) : (
          <Typography>
            You leave the organisations that you are in.
            {organisations_that_go.length > 0 &&
              ` Those where nobody else is go with your account: ${namesOf(organisations_that_go)}.`}
          </Typography>
        )}

        <ConfirmDialog
          open={asksToClose}
          onClose={() => setAsksToClose(false)}
          title="Close your account?"
          confirm="Close it"
          intent="close-account"
        >
          There is no way back, and nobody can sign up with {user.email_address}{" "}
          again.
          {organisations_that_go.length > 0 &&
            ` ${namesOf(organisations_that_go)} and the apps there are gone too.`}
        </ConfirmDialog>
      </SectionCard>
    </EntityPanel>
  );
}

export const ErrorBoundary = makeTrunkErrorBoundary("Account", {
  error: () => "Something went wrong with opening your account.",
});
