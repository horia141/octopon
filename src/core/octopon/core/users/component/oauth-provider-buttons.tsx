import AppleIcon from "@mui/icons-material/Apple";
import GoogleIcon from "@mui/icons-material/Google";
import { Button, Stack } from "@mui/material";
import type { InviteExternalId } from "@octopon/webapi-client";
import { OctoponAuthProvider } from "@octopon/webapi-client";
import { useContext } from "react";

import { GlobalPropertiesContext } from "#/core/config-client";
import { useGuessedTimezone } from "#/core/users/component/use-guessed-timezone";

interface OauthProviderButtonsProps {
  /** The invite that they are on the way to use, if any. */
  inviteId: InviteExternalId | null;
}

/** Signing up or in with an account elsewhere, on an instance that has that. */
export function OauthProviderButtons(props: OauthProviderButtonsProps) {
  const { authProvider } = useContext(GlobalPropertiesContext);
  const timezone = useGuessedTimezone();

  if (authProvider !== OctoponAuthProvider.LOCAL_GOOGLE_APPLE) {
    return null;
  }

  const query = new URLSearchParams({ timezone });
  if (props.inviteId !== null) {
    query.set("invite", props.inviteId);
  }

  // Not links inside the app, as they leave it.
  return (
    <Stack direction="row" spacing={1}>
      <Button
        href={`/app/lifecycle/init/google/prepare?${query}`}
        variant="outlined"
        fullWidth
        startIcon={<GoogleIcon />}
      >
        Google
      </Button>
      <Button
        href={`/app/lifecycle/init/apple/prepare?${query}`}
        variant="outlined"
        fullWidth
        startIcon={<AppleIcon />}
      >
        Apple
      </Button>
    </Stack>
  );
}
