import { ThemeProvider } from "@mui/material";
import { getGuestApiClient } from "@octopon/core/infra/api-clients.server";
import { buildStrataTheme } from "@octopon/core/infra/component/strata-theme";
import { render, screen } from "@testing-library/react";
import { createRoutesStub } from "react-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

import Index, { loader } from "~/routes/index";

vi.mock("@octopon/core/config-server", () => ({
  GLOBAL_PROPERTIES: { publicName: "The Product", description: "What it does" },
}));
vi.mock("@octopon/core/infra/api-clients.server", () => ({
  getGuestApiClient: vi.fn(),
}));

const healthCheck = vi.fn();

function open() {
  const Site = createRoutesStub([
    { path: "/", Component: Index, loader, HydrateFallback: () => null },
  ]);
  render(
    <ThemeProvider theme={buildStrataTheme()}>
      <Site />
    </ThemeProvider>,
  );
}

describe("the first page", () => {
  beforeEach(() => {
    vi.mocked(getGuestApiClient).mockReturnValue({
      health: { healthCheck },
    } as never);
  });

  it("says that everything works", async () => {
    healthCheck.mockResolvedValue({ database_works: true });

    open();

    expect(
      await screen.findByRole("heading", { name: "The Product" }),
    ).toBeInTheDocument();
    expect(screen.getByText("What it does")).toBeInTheDocument();
    expect(screen.getByText("The server works")).toBeInTheDocument();
    expect(screen.getByText("The database works")).toBeInTheDocument();
  });

  it("says that the database does not", async () => {
    healthCheck.mockResolvedValue({ database_works: false });

    open();

    expect(
      await screen.findByText("The database does not work"),
    ).toBeInTheDocument();
    expect(screen.getByText("The server works")).toBeInTheDocument();
  });

  it("says that the server does not, and nothing of the database", async () => {
    const said = vi.spyOn(console, "error").mockImplementation(() => undefined);
    const failure = new TypeError("fetch failed");
    healthCheck.mockRejectedValue(failure);

    open();

    expect(
      await screen.findByText("The server does not work"),
    ).toBeInTheDocument();
    expect(screen.queryByText(/database/)).not.toBeInTheDocument();
    expect(said).toHaveBeenCalledWith(failure);
  });
});
