import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import Home, { meta } from "~/routes/home";

describe("the landing page", () => {
  it("says what the product is, and leads to it", () => {
    render(<Home />);

    expect(
      screen.getByRole("heading", { name: "The Product" }),
    ).toBeInTheDocument();
    expect(screen.getByText("What it does")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Open the app" })).toHaveAttribute(
      "href",
      "https://app.example.com",
    );
  });

  it("tells search engines the same", () => {
    expect(meta()).toEqual([
      { title: "The Product" },
      { name: "description", content: "What it does" },
    ]);
  });
});
