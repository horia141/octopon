import { screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";

import { renderWithProviders } from "#/core/testing/render";
import { recordPosts } from "#/core/testing/route-page";
import {
  type NativeSignInCode,
  useNativeSignIn,
} from "#/core/users/component/use-native-sign-in";

const ACTION = "/sign-in";

afterEach(() => {
  vi.restoreAllMocks();
});

function show(ask: () => Promise<NativeSignInCode | null>) {
  const posts = recordPosts();
  function Page() {
    const { isAsking, hasFailed, signIn } = useNativeSignIn();
    return (
      <>
        <button disabled={isAsking} onClick={() => void signIn(ask, ACTION)}>
          Ask
        </button>
        {hasFailed && "It failed"}
      </>
    );
  }
  const { user } = renderWithProviders(<Page />, {
    routes: [{ path: ACTION, action: posts.action, Component: () => "Posted" }],
  });
  return { user, posts };
}

it.each([
  [{ code: "c", userJson: null }, { code: "c" }],
  [
    { code: "c", userJson: "{}" },
    { code: "c", user: "{}" },
  ],
])("posts what the phone gave: %j", async (signedIn, posted) => {
  const { user, posts } = show(() => Promise.resolve(signedIn));

  await user.click(screen.getByRole("button"));

  expect(await screen.findByText("Posted")).toBeInTheDocument();
  expect(posts.all).toEqual([posted]);
});

it("leaves everything as it was if they change their mind", async () => {
  let changeMind: (none: null) => void = () => {};
  const { user, posts } = show(
    () => new Promise((resolve) => (changeMind = resolve)),
  );

  await user.click(screen.getByRole("button"));
  expect(screen.getByRole("button")).toBeDisabled();
  changeMind(null);

  await expect.poll(() => screen.getByRole("button")).toBeEnabled();
  expect(screen.queryByText("It failed")).not.toBeInTheDocument();
  expect(posts.all).toEqual([]);
});

it("says that it failed until they try again", async () => {
  vi.spyOn(console, "error").mockImplementation(() => {});
  const ask = vi
    .fn()
    .mockRejectedValueOnce(new Error("There is no such client"))
    .mockResolvedValueOnce(null);
  const { user, posts } = show(ask);

  await user.click(screen.getByRole("button"));
  expect(await screen.findByText("It failed")).toBeInTheDocument();

  await user.click(screen.getByRole("button"));
  await expect.poll(() => screen.queryByText("It failed")).toBeNull();
  expect(posts.all).toEqual([]);
});
