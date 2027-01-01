import PersonIcon from "@mui/icons-material/PersonOutlined";
import { UserRole } from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";

import { ShellMenuContext } from "#/core/infra/component/shell/shell-menu-context";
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
          role: UserRole.STANDARD,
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

it("leads to the places of their own, and is marked while on one", async () => {
  const onNavigate = vi.fn();
  const { user } = renderWithProviders(
    <ShellMenuContext.Provider
      value={{
        entries: [],
        ownEntries: [{ label: "Admin", to: "/app/admin", icon: PersonIcon }],
        newEntries: [],
      }}
    >
      <StrataAccountMenu expanded={false} onNavigate={onNavigate} />
    </ShellMenuContext.Provider>,
    { path: "/app/admin/users" },
  );

  const account = await screen.findByRole("button", { name: "Account" });
  expect(account).toHaveAttribute("aria-current", "page");
  await user.click(account);
  const admin = screen.getByRole("menuitem", { name: "Admin" });
  expect(admin).toHaveAttribute("href", "/app/admin");
  await user.click(admin);

  expect(onNavigate).toHaveBeenCalledOnce();
});
