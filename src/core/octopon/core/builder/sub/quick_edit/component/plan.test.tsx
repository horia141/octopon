import { render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { Plan } from "#/core/builder/sub/quick_edit/component/plan";

describe("what the agent is working through", () => {
  it("says how far each of it is, in words too", () => {
    render(
      <Plan
        steps={[
          { what: "Look", started: true, done: true },
          { what: "Write", started: true, done: false },
          { what: "Test", started: false, done: false },
        ]}
      />,
    );

    expect(
      within(screen.getByRole("list", { name: "Plan" }))
        .getAllByRole("img")
        .map((it) => it.getAttribute("aria-label")),
    ).toEqual(["Done", "Started", "To do"]);
    expect(screen.getByText("Write")).toBeVisible();
  });

  it("is not there if it made none", () => {
    render(<Plan steps={[]} />);
    expect(screen.queryByRole("list")).toBeNull();
  });
});
