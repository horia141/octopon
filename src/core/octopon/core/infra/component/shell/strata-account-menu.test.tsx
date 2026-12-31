import { screen } from "@testing-library/react";
import { expect, it } from "vitest";

import { StrataAccountMenu } from "#/core/infra/component/shell/strata-account-menu";
import { TopLevelInfoContext } from "#/core/infra/top-level-context";
import { renderWithProviders } from "#/core/testing/render";

it("says who is signed in, and signs them out", async () => {
  const { user } = renderWithProviders(
    <TopLevelInfoContext.Provider
      value={{
        user: {
          ref_id: "1",
          name: "Ada",
          email_address: "ada@example.com",
          timezone: "Europe/London",
        },
        organisations: [],
        organisation: null,
      }}
    >
      <StrataAccountMenu expanded={false} />
    </TopLevelInfoContext.Provider>,
  );

  const account = await screen.findByRole("button", { name: "Account" });
  expect(account).toHaveAttribute("aria-expanded", "false");
  await user.click(account);
  expect(screen.getByText("Ada")).toBeInTheDocument();
  expect(screen.getByText("ada@example.com")).toBeInTheDocument();

  const signOut = screen.getByRole<HTMLButtonElement>("menuitem", {
    name: "Sign out",
  });
  // It loads the whole document again, so the browser posts the form itself.
  expect(signOut.form).toHaveAttribute("action", "/app/lifecycle/logout");
  expect(signOut.form).toHaveAttribute("method", "post");

  await user.keyboard("{Escape}");
  expect(account).toHaveAttribute("aria-expanded", "false");
});
