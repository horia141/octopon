import { screen } from "@testing-library/react";
import { expect, it } from "vitest";

import { FolderPath } from "#/core/apps/sub/source/component/folder-path";
import { renderWithProviders } from "#/core/testing/render";

it("leads to each folder that the folder is in", () => {
  renderWithProviders(
    <FolderPath organisationId="12" appId="7" folder="src/a folder/core" />,
  );

  const path = screen.getByRole("navigation", { name: "Folder" });
  expect(path).toHaveTextContent("Top / src / a folder / core");
  const files = "/app/organisations/12/apps/7/files";
  expect(
    screen.getAllByRole("link").map((link) => link.getAttribute("href")),
  ).toEqual([files, `${files}/folder/src`, `${files}/folder/src/a%20folder`]);
  expect(screen.getByText("core")).toHaveAttribute("aria-current", "page");
});
