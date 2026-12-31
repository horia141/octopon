import { screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { GlobalPropertiesContext } from "#/core/config-client";
import { Title } from "#/core/infra/component/title";
import { renderWithProviders } from "#/core/testing/render";

describe("Title", () => {
  it("names the product", async () => {
    renderWithProviders(
      <GlobalPropertiesContext.Provider
        value={
          { publicName: "The Product" } as React.ContextType<
            typeof GlobalPropertiesContext
          >
        }
      >
        <Title hideOnSmallScreen />
      </GlobalPropertiesContext.Provider>,
    );

    expect(await screen.findByText("The Product")).toBeTruthy();
  });
});
