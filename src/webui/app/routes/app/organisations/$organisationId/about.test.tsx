import { Providers } from "@octopon/core/testing/render";
import { signedInPage } from "@octopon/core/testing/signed-in-page";
import { render, screen } from "@testing-library/react";
import { createRoutesStub } from "react-router";
import { expect, it } from "vitest";

import OrganisationAbout from "~/routes/app/organisations/$organisationId/about";

it("leads to the properties and to the members", async () => {
  const SignedIn = signedInPage();
  const Site = createRoutesStub([
    {
      path: "/app/organisations/:organisationId/about",
      Component: () => (
        <Providers>
          <SignedIn>
            <OrganisationAbout />
          </SignedIn>
        </Providers>
      ),
    },
  ]);
  render(<Site initialEntries={["/app/organisations/12/about"]} />);

  expect(
    await screen.findByRole("link", { name: "Properties" }),
  ).toHaveAttribute("href", "/app/organisations/12/about/properties");
  expect(screen.getByRole("link", { name: "Members" })).toHaveAttribute(
    "href",
    "/app/organisations/12/about/members",
  );
});
