import { screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";

import { renderWithProviders } from "#/core/testing/render";
import { WithGoogleApple } from "#/core/testing/with-google-apple";
import { OauthProviderButtons } from "#/core/users/component/oauth-provider-buttons";

vi.mock("#/core/common/timezone", () => ({
  guessTimezone: () => "Europe/Bucharest",
}));

it.each([
  [null, ""],
  ["an-invite", "&invite=an-invite"],
])("takes the timezone and the invite %s along", (inviteId, query) => {
  renderWithProviders(<OauthProviderButtons inviteId={inviteId} />, {
    wrapper: WithGoogleApple,
  });

  for (const [name, provider] of [
    ["Google", "google"],
    ["Apple", "apple"],
  ]) {
    expect(screen.getByRole("link", { name })).toHaveAttribute(
      "href",
      `/app/lifecycle/init/${provider}/prepare?timezone=Europe%2FBucharest${query}`,
    );
  }
});

it("is not there where people only have a password", () => {
  renderWithProviders(<OauthProviderButtons inviteId={null} />);

  expect(screen.queryByRole("link")).not.toBeInTheDocument();
});
