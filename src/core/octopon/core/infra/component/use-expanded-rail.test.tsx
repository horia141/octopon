import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { createRoutesStub } from "react-router";
import { describe, expect, it } from "vitest";

import { useExpandedRail } from "#/core/infra/component/use-expanded-rail";
import { recordPosts } from "#/core/testing/route-page";

function Menu() {
  const [expanded, toggle] = useExpandedRail();
  return <button onClick={toggle}>{expanded ? "wide" : "narrow"}</button>;
}

/** The menu in a site whose settings are as the last post left them. */
function show(saves = true) {
  const posts = recordPosts();
  const Site = createRoutesStub([
    {
      id: "root",
      path: "/",
      HydrateFallback: () => null,
      loader: () => ({
        useExpandedRail: saves && posts.last()?.useExpandedRail === "true",
      }),
      children: [
        { index: true, Component: Menu },
        { path: "app/account", action: posts.action },
      ],
    },
  ]);
  render(<Site />);
  return { posts, user: userEvent.setup() };
}

describe("the width of the menu", () => {
  it("is what the user has saved, and saves what they change it to", async () => {
    const { posts, user } = show();

    await user.click(await screen.findByRole("button", { name: "narrow" }));
    expect(
      await screen.findByRole("button", { name: "wide" }),
    ).toBeInTheDocument();
    await expect
      .poll(() => posts.last())
      .toEqual({
        intent: "row",
        row: "expanded-rail",
        useExpandedRail: "true",
      });

    await user.click(await screen.findByRole("button", { name: "wide" }));
    expect(
      await screen.findByRole("button", { name: "narrow" }),
    ).toBeInTheDocument();
  });

  it("goes back to what is saved when it could not be changed", async () => {
    const { posts, user } = show(false);

    await user.click(await screen.findByRole("button", { name: "narrow" }));

    await expect.poll(() => posts.all.length).toBe(1);
    expect(
      await screen.findByRole("button", { name: "narrow" }),
    ).toBeInTheDocument();
  });

  it("is narrow where there are no settings", async () => {
    const Site = createRoutesStub([{ path: "/", Component: Menu }]);
    render(<Site />);

    expect(
      await screen.findByRole("button", { name: "narrow" }),
    ).toBeInTheDocument();
  });
});
