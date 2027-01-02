import { screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { TemplatePicker } from "#/core/apps/sub/template/component/template-picker";
import { SOME_TEMPLATES } from "#/core/apps/sub/template/testing/template";
import { aFieldError } from "#/core/infra/action-result";
import { renderWithProviders } from "#/core/testing/render";

describe("picking a template", () => {
  it("says what each is for, and picks none for the user", () => {
    renderWithProviders(
      <TemplatePicker
        templates={SOME_TEMPLATES}
        inputsEnabled={true}
        actionResult={undefined}
      />,
    );

    expect(
      screen.getByRole("radiogroup", { name: "What it starts from" }),
    ).toBeInTheDocument();
    const radios = screen.getAllByRole("radio");
    expect(radios).toHaveLength(2);
    for (const radio of radios) {
      expect(radio).not.toBeChecked();
    }
    expect(
      screen.getByRole("radio", { name: "Command line program" }),
    ).toHaveAccessibleDescription(/Scripts and tools.*A command in Python/u);
  });

  it("picks one by a click anywhere on its card", async () => {
    const { user } = renderWithProviders(
      <TemplatePicker
        templates={SOME_TEMPLATES}
        inputsEnabled={true}
        actionResult={undefined}
      />,
    );

    await user.click(screen.getByText("Only the documents"));
    expect(screen.getByRole("radio", { name: "Empty" })).toBeChecked();

    await user.click(screen.getByText("Command line program"));
    expect(screen.getByRole("radio", { name: "Empty" })).not.toBeChecked();
    expect(
      screen.getByRole("radio", { name: "Command line program" }),
    ).toBeChecked();
  });

  it("says what is wrong, and waits while it is saved", () => {
    renderWithProviders(
      <TemplatePicker
        templates={SOME_TEMPLATES}
        inputsEnabled={false}
        actionResult={aFieldError("/template", "Pick one")}
      />,
    );

    expect(screen.getByText("Pick one")).toBeVisible();
    expect(screen.getByRole("radio", { name: "Empty" })).toBeDisabled();
  });
});
