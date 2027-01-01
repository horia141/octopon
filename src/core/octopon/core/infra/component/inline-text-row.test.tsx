import { screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import {
  InlineTextRow,
  needsText,
} from "#/core/infra/component/inline-text-row";
import { renderRoute } from "#/core/testing/render";
import { recordPosts } from "#/core/testing/route-page";

const PATH = "/app/organisations/12/apps/3";

function show({
  multiline,
  inputsEnabled = true,
}: { multiline?: boolean; inputsEnabled?: boolean } = {}) {
  const posts = recordPosts({ theType: "no-error-some-data", data: {} });
  const Page = () => (
    <InlineTextRow
      action={PATH}
      row="name"
      field="name"
      label="Name"
      saved="Old"
      inputsEnabled={inputsEnabled}
      validate={needsText("An app needs a name")}
      multiline={multiline}
      maxLength={8}
    />
  );
  const rendered = renderRoute(
    { default: Page },
    { path: PATH, action: posts.action },
  );
  return { ...rendered, posts };
}

const state = () =>
  document
    .querySelector("[data-inline-row='name']")
    ?.getAttribute("data-inline-state");

describe("InlineTextRow", () => {
  it("takes no more than there is room for", async () => {
    const { user } = show();

    const box = await screen.findByRole("textbox", { name: "Name" });
    await user.type(box, " and more");

    expect(box).toHaveValue("Old and ");
  });

  it("saves the text on Enter, as its row", async () => {
    const { user, posts } = show();

    const box = await screen.findByRole("textbox", { name: "Name" });
    expect(box).toHaveValue("Old");
    await user.clear(box);
    await user.type(box, "New{Enter}");

    await expect
      .poll(() => posts.last())
      .toEqual({ intent: "row", row: "name", name: "New" });
  });

  it("saves it when it loses the focus", async () => {
    const { user, posts } = show();

    await user.type(await screen.findByRole("textbox", { name: "Name" }), "er");
    await user.tab();

    await expect
      .poll(() => posts.last())
      .toEqual({ intent: "row", row: "name", name: "Older" });
  });

  it("holds a text it would refuse", async () => {
    const { user, posts } = show();

    await user.clear(await screen.findByRole("textbox", { name: "Name" }));
    await user.keyboard("{Enter}");

    await expect.poll(state).toBe("held");
    expect(posts.last()).toBeUndefined();
  });

  it("takes a new line in a box of several, saving on leaving it", async () => {
    const { user, posts } = show({ multiline: true });

    const box = await screen.findByRole("textbox", { name: "Name" });
    await user.type(box, "{Enter}line");
    expect(posts.last()).toBeUndefined();
    await user.tab();

    await expect
      .poll(() => posts.last())
      .toEqual({ intent: "row", row: "name", name: "Old\nline" });
  });

  it("changes nothing when inputs are off", async () => {
    show({ inputsEnabled: false });

    expect(await screen.findByRole("textbox", { name: "Name" })).toBeDisabled();
  });
});
