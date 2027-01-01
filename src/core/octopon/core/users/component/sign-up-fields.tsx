import { FormControl, InputLabel, OutlinedInput } from "@mui/material";
import { useSyncExternalStore } from "react";

import { guessTimezone } from "#/core/common/timezone";
import type { SomeErrorNoData } from "#/core/infra/action-result";
import { FieldError } from "#/core/infra/component/errors";
import { Password } from "#/core/users/component/password";

interface SignUpFieldsProps {
  inputsEnabled: boolean;
  actionResult: SomeErrorNoData | undefined;
  /** The one address that can sign up here, on the page of an invite. */
  fixedEmailAddress?: string;
}

/** What somebody fills in to sign up. */
export function SignUpFields(props: SignUpFieldsProps) {
  const { inputsEnabled, actionResult } = props;
  // Only the browser knows, so it is UTC until the page is alive in it. It does
  // not change while somebody signs up, so there is nothing to subscribe to.
  const timezone = useSyncExternalStore(
    () => () => undefined,
    guessTimezone,
    () => "UTC",
  );

  return (
    <>
      <input type="hidden" name="userTimezone" value={timezone} />
      <FieldError actionResult={actionResult} fieldName="/user_timezone" />

      <FormControl fullWidth>
        <InputLabel htmlFor="userEmailAddress">Email address</InputLabel>
        <OutlinedInput
          id="userEmailAddress"
          label="Email address"
          name="userEmailAddress"
          type="email"
          autoComplete="email"
          readOnly={!inputsEnabled || props.fixedEmailAddress !== undefined}
          disabled={!inputsEnabled}
          defaultValue={props.fixedEmailAddress ?? ""}
        />
        <FieldError
          actionResult={actionResult}
          fieldName="/user_email_address"
        />
      </FormControl>

      <FormControl fullWidth>
        <InputLabel htmlFor="userName">Name</InputLabel>
        <OutlinedInput
          id="userName"
          label="Name"
          name="userName"
          type="text"
          autoComplete="name"
          readOnly={!inputsEnabled}
          disabled={!inputsEnabled}
          defaultValue=""
        />
        <FieldError actionResult={actionResult} fieldName="/user_name" />
      </FormControl>

      <FormControl fullWidth>
        <InputLabel htmlFor="authPassword">Password</InputLabel>
        <Password
          label="Password"
          name="authPassword"
          autoComplete="new-password"
          inputsEnabled={inputsEnabled}
        />
        <FieldError actionResult={actionResult} fieldName="/auth_password" />
      </FormControl>

      <FormControl fullWidth>
        <InputLabel htmlFor="authPasswordRepeat">Repeat password</InputLabel>
        <Password
          label="Repeat password"
          name="authPasswordRepeat"
          autoComplete="new-password"
          inputsEnabled={inputsEnabled}
        />
        <FieldError
          actionResult={actionResult}
          fieldName="/auth_password_repeat"
        />
      </FormControl>
    </>
  );
}
