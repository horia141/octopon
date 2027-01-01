import AppleIcon from "@mui/icons-material/Apple";
import GoogleIcon from "@mui/icons-material/Google";
import { Alert, Button, Stack } from "@mui/material";
import type { InviteExternalId } from "@octopon/webapi-client";
import { OctoponAuthProvider } from "@octopon/webapi-client";
import { type ReactNode, useContext } from "react";
import { useNavigation } from "react-router";

import { GlobalPropertiesContext } from "#/core/config-client";
import { useGuessedTimezone } from "#/core/users/component/use-guessed-timezone";
import {
  type NativeSignInHandlers,
  useNativeSignIn,
} from "#/core/users/component/use-native-sign-in";

interface OauthProviderButtonsProps {
  /** The invite that they are on the way to use, if any. */
  inviteId: InviteExternalId | null;
  disabled?: boolean;
  /** Set where the phone asks them. The page of Google or Apple does not work there. */
  nativeSignIn?: NativeSignInHandlers;
}

/** Signing up or in with an account elsewhere, on an instance that has that. */
export function OauthProviderButtons(props: OauthProviderButtonsProps) {
  const { authProvider } = useContext(GlobalPropertiesContext);
  const timezone = useGuessedTimezone();
  const navigation = useNavigation();
  const native = useNativeSignIn();

  if (authProvider !== OctoponAuthProvider.LOCAL_GOOGLE_APPLE) {
    return null;
  }

  const query = new URLSearchParams({ timezone });
  if (props.inviteId !== null) {
    query.set("invite", props.inviteId);
  }

  const { nativeSignIn } = props;
  const signInWithApple = nativeSignIn?.signInWithApple;

  function buttonOf(
    provider: "google" | "apple",
    name: string,
    icon: ReactNode,
    ask?: NativeSignInHandlers["signInWithGoogle"],
  ) {
    const path = `/app/lifecycle/init/${provider}`;
    return (
      <Button
        variant="outlined"
        fullWidth
        startIcon={icon}
        disabled={
          props.disabled || native.isAsking || navigation.state !== "idle"
        }
        {...(ask
          ? {
              onClick: () => void native.signIn(ask, `${path}/native?${query}`),
            }
          : // Not a link inside the app, as it leaves it.
            { href: `${path}/prepare?${query}` })}
      >
        {name}
      </Button>
    );
  }

  return (
    <Stack spacing={1}>
      {native.hasFailed && (
        <Alert severity="error">Could not sign in. Please try again.</Alert>
      )}
      <Stack direction="row" spacing={1}>
        {buttonOf(
          "google",
          "Google",
          <GoogleIcon />,
          nativeSignIn?.signInWithGoogle,
        )}
        {signInWithApple !== null &&
          buttonOf("apple", "Apple", <AppleIcon />, signInWithApple)}
      </Stack>
    </Stack>
  );
}
