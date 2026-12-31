import { screen } from "@testing-library/react";
import { expect, it } from "vitest";

import { EntityCard, EntityLink } from "#/core/infra/component/entity-card";
import { renderWithProviders } from "#/core/testing/render";

it("is a row of a list, which opens what it is about", async () => {
  const { user } = renderWithProviders(
    <EntityCard entityId="organisation-12">
      <EntityLink to="/organisations/12">Analytical Engines</EntityLink>
    </EntityCard>,
    {
      routes: [{ path: "/organisations/12", Component: () => <p>Opened</p> }],
    },
  );

  const link = await screen.findByRole("link", { name: "Analytical Engines" });
  expect(link.closest("#organisation-12")).toHaveAttribute(
    "data-strata-item",
    "",
  );
  await user.click(link);

  expect(await screen.findByText("Opened")).toBeInTheDocument();
});
