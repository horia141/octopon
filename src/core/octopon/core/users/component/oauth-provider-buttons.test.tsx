import { screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { renderWithProviders } from "#/core/testing/render";
import { recordPosts } from "#/core/testing/route-page";
import { WithGoogleApple } from "#/core/testing/with-google-apple";
import { OauthProviderButtons } from "#/core/users/component/oauth-provider-buttons";
import type { NativeSignInHandlers } from "#/core/users/component/use-native-sign-in";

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

it("cannot be used where neither way works", () => {
  renderWithProviders(<OauthProviderButtons inviteId={null} disabled />, {
    wrapper: WithGoogleApple,
  });

  for (const name of ["Google", "Apple"]) {
    expect(screen.getByText(name)).toHaveAttribute("aria-disabled", "true");
  }
});

describe("where the phone asks", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  function show(nativeSignIn: NativeSignInHandlers, provider: string) {
    const posts = recordPosts();
    let search: string | null = null;
    const { user } = renderWithProviders(
      <OauthProviderButtons inviteId="an-invite" nativeSignIn={nativeSignIn} />,
      {
        wrapper: WithGoogleApple,
        routes: [
          {
            path: `/app/lifecycle/init/${provider}/native`,
            action: (args) => {
              search = new URL(args.request.url).search;
              return posts.action(args);
            },
            Component: () => "Signed in",
          },
        ],
      },
    );
    return { user, posts, search: () => search };
  }

  it.each([
    ["Google", "google"],
    ["Apple", "apple"],
  ])("posts what it gave for %s", async (name, provider) => {
    const { user, posts, search } = show(
      {
        signInWithGoogle: async () => ({ code: "google", userJson: null }),
        signInWithApple: async () => ({ code: "apple", userJson: null }),
      },
      provider,
    );

    await user.click(screen.getByRole("button", { name }));

    expect(await screen.findByText("Signed in")).toBeInTheDocument();
    expect(posts.all).toEqual([{ code: provider }]);
    expect(search()).toBe("?timezone=Europe%2FBucharest&invite=an-invite");
  });

  it("has no Apple if the phone does not, and says what failed", async () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    const { user } = show(
      {
        signInWithGoogle: () => Promise.reject(new Error("No such client")),
        signInWithApple: null,
      },
      "google",
    );

    expect(screen.queryByText("Apple")).not.toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Google" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Could not sign in. Please try again.",
    );
  });
});

it("is not there where people only have a password", () => {
  renderWithProviders(<OauthProviderButtons inviteId={null} />);

  expect(screen.queryByRole("link")).not.toBeInTheDocument();
});
