import { screen } from "@testing-library/react";
import { expect, it } from "vitest";

import { renderWithProviders } from "#/core/testing/render";
import { SignUpFields } from "#/core/users/component/sign-up-fields";

it("asks for an address, and says what is wrong with it", () => {
  renderWithProviders(
    <SignUpFields
      inputsEnabled={true}
      actionResult={{
        theType: "some-error-no-data",
        globalError: null,
        fieldErrors: { "/user_email_address": "It is not one" },
      }}
    />,
  );

  expect(screen.getByLabelText("Email address")).toHaveValue("");
  expect(screen.getByText("It is not one")).toBeInTheDocument();
});

it("takes no other address than the one of an invite", async () => {
  const { user } = renderWithProviders(
    <SignUpFields
      inputsEnabled={true}
      actionResult={undefined}
      fixedEmailAddress="bob@example.com"
    />,
  );

  const field = screen.getByLabelText("Email address");
  await user.type(field, "x");

  expect(field).toHaveValue("bob@example.com");
});
