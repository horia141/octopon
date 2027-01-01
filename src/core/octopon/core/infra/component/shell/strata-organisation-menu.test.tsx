import { OrganisationRole, UserRole } from "@octopon/webapi-client";
import { screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";

import { StrataOrganisationMenu } from "#/core/infra/component/shell/strata-organisation-menu";
import {
  type OwnOrganisation,
  TopLevelInfoContext,
} from "#/core/infra/top-level-context";
import { renderWithProviders } from "#/core/testing/render";

const ENGINES = {
  ref_id: "12",
  name: "Analytical Engines",
  role: OrganisationRole.OWNER,
};
const LOOMS = { ref_id: "13", name: "Looms", role: OrganisationRole.MEMBER };

function show(
  organisation: OwnOrganisation | null,
  onNavigate: () => void = () => {},
) {
  return renderWithProviders(
    <TopLevelInfoContext.Provider
      value={{
        user: {
          ref_id: "1",
          name: "Ada",
          email_address: "ada@example.com",
          timezone: "Europe/London",
          role: UserRole.STANDARD,
        },
        organisations: organisation === null ? [] : [ENGINES, LOOMS],
        organisation,
      }}
    >
      <p>The menu</p>
      <StrataOrganisationMenu expanded onNavigate={onNavigate} />
    </TopLevelInfoContext.Provider>,
    {
      routes: [
        {
          path: "/app/organisations/13/apps",
          Component: () => <p>The apps of Looms</p>,
        },
      ],
    },
  );
}

it("says which organisation it is, and switches to another", async () => {
  const onNavigate = vi.fn();
  const { user } = show(ENGINES, onNavigate);

  await user.click(
    await screen.findByRole("button", { name: "Analytical Engines" }),
  );
  expect(
    screen.getByRole("menuitem", { name: "Analytical Engines" }),
  ).toHaveAttribute("aria-current", "true");
  await user.click(screen.getByRole("menuitem", { name: "Looms" }));

  expect(await screen.findByText("The apps of Looms")).toBeInTheDocument();
  expect(onNavigate).toHaveBeenCalledOnce();
});

it("leads to all of them, and to creating one", async () => {
  const { user } = show(ENGINES);

  const button = await screen.findByRole("button", {
    name: "Analytical Engines",
  });
  await user.click(button);
  expect(
    screen.getByRole("menuitem", { name: "All organisations" }),
  ).toHaveAttribute("href", "/app/organisations");
  expect(
    screen.getByRole("menuitem", { name: "New organisation" }),
  ).toHaveAttribute("href", "/app/organisations/new");

  await user.keyboard("{Escape}");
  expect(button).toHaveAttribute("aria-expanded", "false");
});

it("is not there for somebody who is in none", async () => {
  show(null);

  await screen.findByText("The menu");
  expect(screen.queryByRole("button")).toBeNull();
});
