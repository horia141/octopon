import { screen } from "@testing-library/react";
import { expect, it } from "vitest";

import { ReadOnlyField } from "#/core/infra/component/read-only-field";
import { renderWithProviders } from "#/core/testing/render";

it("shows a value that nobody can change", async () => {
  const { user } = renderWithProviders(
    <ReadOnlyField id="status" label="Status" value="Pending" />,
  );

  const field = screen.getByLabelText("Status");
  await user.type(field, "!");

  expect(field).toHaveValue("Pending");
});

it("shows all the lines of one that has several", () => {
  renderWithProviders(
    <ReadOnlyField id="note" label="Note" value={"Hi!\nJoin us."} multiline />,
  );

  expect(screen.getByLabelText("Note")).toHaveValue("Hi!\nJoin us.");
});
