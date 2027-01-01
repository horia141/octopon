import {
  Alert,
  Autocomplete,
  Button,
  FormControlLabel,
  MenuItem,
  Select,
  Stack,
  Switch,
  TextField,
  Typography,
} from "@mui/material";
import { allTimezones } from "@octopon/core/common/timezone";
import { GlobalPropertiesContext } from "@octopon/core/config-client";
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
import { NestedOutlet } from "@octopon/core/infra/component/layout/nested-outlet";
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
import { SIGN_IN_PROBLEM_NAME } from "@octopon/core/infra/names";
import { ACCOUNT_PATH, PASSWORD_PATH } from "@octopon/core/infra/routes";
import { standardShouldRevalidate } from "@octopon/core/infra/section-filters";
import type { StrataHandle } from "@octopon/core/infra/strata/strata-handle";
import { isNotified } from "@octopon/core/notifications/component/device-notifications";
import { TurnOnNotifications } from "@octopon/core/notifications/component/turn-on-notifications";
import { loadNotifications } from "@octopon/core/notifications/notifications.server";
import { authMethodName } from "@octopon/core/users/auth-method";
import {
  type NativeSignInHandlers,
  useNativeSignIn,
} from "@octopon/core/users/component/use-native-sign-in";
import { DeviceList } from "@octopon/core/users/sub/device/component/device-list";
import { loadDeviceCookie } from "@octopon/core/users/sub/device/device-cookie.server";
import {
  ColorScheme,
  OctoponAuthProvider,
  UserAuthMethod,
  UserRole,
} from "@octopon/webapi-client";
import { useContext, useMemo, useState } from "react";
import type { ActionFunctionArgs, LoaderFunctionArgs } from "react-router";
import {
  data,
  Link,
  useActionData,
  useLoaderData,
  useNavigation,
} from "react-router";
import { z } from "zod";
import { parseForm } from "zodix";

import { useOauthProviderButtonProps } from "~/logic/native-sign-in";
import { logoutAndRedirect } from "~/routes/app/lifecycle/logout.server";
import { commitSession, getSession } from "~/sessions";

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
  z.object({
    intent: z.literal("unlink"),
    authMethod: z.nativeEnum(UserAuthMethod),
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
    const [
      user,
      { web_ui_settings },
      { devices },
      { id: currentDeviceId },
      notifications,
    ] = await Promise.all([
      apiClient.useCase.loadUser({}),
      apiClient.useCase.loadWebUiSettings({}),
      apiClient.useCase.findDevices({}),
      loadDeviceCookie(request),
      loadNotifications(apiClient),
    ]);

    // What they come back from Google or Apple with, if connecting that did not
    // work. It is shown once.
    const session = await getSession(request.headers.get("Cookie"));
    const connectProblem: string | null =
      session.get(SIGN_IN_PROBLEM_NAME) ?? null;
    return data(
      {
        ...user,
        web_ui_settings,
        devices,
        currentDeviceId,
        notifications,
        connectProblem,
      },
      connectProblem === null
        ? {}
        : { headers: { "Set-Cookie": await commitSession(session) } },
    );
  } catch (error) {
    handleLoaderApiError(error);
  }
}

export async function action({ request }: ActionFunctionArgs) {
  const apiClient = await getLoggedInApiClient(request);
  const form = await parseForm(request, AccountFormSchema);

  try {
    if (form.intent === "close-account") {
      await apiClient.useCase.closeAccount({});
      return await logoutAndRedirect(request);
    }
    if (form.intent === "unlink") {
      await apiClient.useCase.unlinkAuthMethod({
        auth_method: form.authMethod,
      });
      return noErrorNoData();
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
    return handleActionApiError(error, form.intent);
  }
}

export const shouldRevalidate = standardShouldRevalidate;

/** Names, as in "Looms, Engines". */
function namesOf(organisations: readonly { name: string }[]): string {
  return organisations.map(({ name }) => name).join(", ");
}

/** Where to go to connect one, for those that are an account elsewhere. */
const CONNECT_PATHS: Partial<Record<UserAuthMethod, string>> = {
  [UserAuthMethod.GOOGLE]: "/app/lifecycle/link/google",
  [UserAuthMethod.APPLE]: "/app/lifecycle/link/apple",
};

/** What the phone asks for it with, if it does. */
function nativeSignInOf(
  method: UserAuthMethod,
  nativeSignIn: NativeSignInHandlers | undefined,
) {
  return method === UserAuthMethod.APPLE
    ? nativeSignIn?.signInWithApple
    : nativeSignIn?.signInWithGoogle;
}

/** A way to sign in that they have, or could add, and what to do about it. */
function WayToSignIn(props: {
  method: UserAuthMethod;
  /** All that they have. */
  has: readonly UserAuthMethod[];
  inputsEnabled: boolean;
  /** Whether what they have elsewhere can be connected from here. */
  canConnect: boolean;
  /** Connects it through the phone, where that is what asks. */
  onConnect?: () => void;
}) {
  const { method, has, inputsEnabled, canConnect, onConnect } = props;
  const [asks, setAsks] = useState(false);
  const isPassword = method === UserAuthMethod.LOCAL;
  const name = authMethodName(method);
  const others = has.filter((it) => it !== method);

  return (
    <Stack
      role="group"
      aria-label={name}
      direction="row"
      spacing={1}
      useFlexGap
      sx={{ alignItems: "center", flexWrap: "wrap" }}
    >
      <Typography sx={{ flexGrow: 1 }}>{name}</Typography>
      {!has.includes(method) ? (
        isPassword ? (
          <Button component={Link} to={PASSWORD_PATH} disabled={!inputsEnabled}>
            Add a password
          </Button>
        ) : (
          <Button
            disabled={!inputsEnabled || !canConnect}
            {...(onConnect
              ? { onClick: onConnect }
              : // Not a link inside the app, as it leaves it.
                { href: `${CONNECT_PATHS[method]}/prepare` })}
          >
            Connect
          </Button>
        )
      ) : (
        <>
          {isPassword ? (
            <Button
              component={Link}
              to={PASSWORD_PATH}
              disabled={!inputsEnabled}
            >
              Change password
            </Button>
          ) : (
            <Typography color="text.secondary">Connected</Typography>
          )}
          {others.length > 0 && (
            <Button onClick={() => setAsks(true)} disabled={!inputsEnabled}>
              {isPassword ? "Remove" : "Disconnect"}
            </Button>
          )}
        </>
      )}

      <ConfirmDialog
        open={asks}
        onClose={() => setAsks(false)}
        title={isPassword ? "Remove your password?" : `Disconnect ${name}?`}
        confirm={isPassword ? "Remove" : "Disconnect"}
        intent="unlink"
      >
        <input type="hidden" name="authMethod" value={method} />
        What is left to sign in with: {others.map(authMethodName).join(", ")}.
        {isPassword && " Your recovery token stops working too."}
      </ConfirmDialog>
    </Stack>
  );
}

/** What somebody looks after about themselves. */
export default function Account() {
  const {
    user,
    auth_methods,
    web_ui_settings,
    devices,
    currentDeviceId,
    notifications,
    organisations_that_go,
    organisations_without_owner,
    connectProblem,
  } = useLoaderData<typeof loader>();
  const { authProvider, publicName } = useContext(GlobalPropertiesContext);
  const actionData = useActionData<typeof action>();
  const navigation = useNavigation();
  const native = useNativeSignIn();
  const { nativeSignIn, disabled: cannotConnect } =
    useOauthProviderButtonProps();
  const inputsEnabled = navigation.state === "idle" && !native.isAsking;
  const canClose =
    user.role !== UserRole.ADMIN && organisations_without_owner.length === 0;
  // Also what they have and cannot use here now, to be able to take it off.
  const waysToSignIn = [
    UserAuthMethod.LOCAL,
    UserAuthMethod.GOOGLE,
    UserAuthMethod.APPLE,
  ].filter(
    (it) =>
      it === UserAuthMethod.LOCAL ||
      auth_methods.includes(it) ||
      (authProvider === OctoponAuthProvider.LOCAL_GOOGLE_APPLE &&
        // A phone that has nothing for it cannot connect it.
        nativeSignInOf(it, nativeSignIn) !== null),
  );
  const notifiedRefIds = (notifications?.devices ?? [])
    .filter(isNotified)
    .map(({ device_ref_id }) => device_ref_id);
  const currentDevice = devices.find((it) => it.device_id === currentDeviceId);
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
        {native.hasFailed && (
          <Alert severity="error">
            Could not connect it. Please try again.
          </Alert>
        )}
        {connectProblem !== null && actionData === undefined && (
          <Alert severity="error">{connectProblem}</Alert>
        )}
        <GlobalError intent="unlink" actionResult={actionData} />
        <ReadOnlyField
          id="account-sign-up-method"
          label="Signed up with"
          value={authMethodName(user.auth_sign_up_method)}
        />
        {waysToSignIn.map((method) => {
          const ask = nativeSignInOf(method, nativeSignIn);
          return (
            <WayToSignIn
              key={method}
              method={method}
              has={auth_methods}
              inputsEnabled={inputsEnabled}
              canConnect={!cannotConnect}
              onConnect={
                ask
                  ? () =>
                      void native.signIn(ask, `${CONNECT_PATHS[method]}/native`)
                  : undefined
              }
            />
          );
        })}
      </SectionCard>

      <SectionCard title="Devices" lends={false}>
        <DeviceList
          devices={devices}
          currentDeviceId={currentDeviceId}
          notifiedRefIds={notifiedRefIds}
        />
      </SectionCard>

      {notifications !== null && (
        <SectionCard title="Notifications" lends={false}>
          <Typography>
            {publicName} can reach you on your devices when it is not open. Each
            of them is on or off, which you can change on its own page.
          </Typography>
          {currentDevice && notifiedRefIds.includes(currentDevice.ref_id) ? (
            <Typography>They are on for this device.</Typography>
          ) : (
            <TurnOnNotifications
              publicKey={notifications.publicKey}
              inputsEnabled={inputsEnabled}
            />
          )}
        </SectionCard>
      )}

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
        <GlobalError intent="close-account" actionResult={actionData} />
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

      <NestedOutlet />
    </EntityPanel>
  );
}

export const ErrorBoundary = makeTrunkErrorBoundary("Account", {
  error: () => "Something went wrong with opening your account.",
});
