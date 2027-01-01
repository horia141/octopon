import { render, screen } from "@testing-library/react";
import { renderToStaticMarkup } from "react-dom/server";
import { expect, it, vi } from "vitest";

import { useGuessedTimezone } from "#/core/users/component/use-guessed-timezone";

vi.mock("#/core/common/timezone", () => ({
  guessTimezone: () => "Europe/Bucharest",
}));

function Shown() {
  return <p>{useGuessedTimezone()}</p>;
}

it("is that of the browser, once the page is alive in it", () => {
  expect(renderToStaticMarkup(<Shown />)).toBe("<p>UTC</p>");

  render(<Shown />);
  expect(screen.getByText("Europe/Bucharest")).toBeInTheDocument();
});
