import { fireEvent, screen } from "@testing-library/react";
import { useState } from "react";
import { Form } from "react-router";
import { expect, it } from "vitest";

import { ConfirmDialog } from "#/core/infra/component/confirm-dialog";
import { renderRoute } from "#/core/testing/render";
import { recordPosts } from "#/core/testing/route-page";

function Page(props: { typeFirst?: string }) {
  const [open, setOpen] = useState(true);
  return (
    <Form method="post">
      <ConfirmDialog
        open={open}
        onClose={() => setOpen(false)}
        title="Remove Bob?"
        confirm="Remove"
        intent="remove"
        typeFirst={props.typeFirst}
      >
        They lose access.
      </ConfirmDialog>
    </Form>
  );
}

it("goes on with it once somebody confirms", async () => {
  const posts = recordPosts();
  const { user } = renderRoute({ default: Page }, { action: posts.action });

  expect(
    await screen.findByRole("dialog", { name: "Remove Bob?" }),
  ).toHaveTextContent("They lose access.");
  await user.click(screen.getByRole("button", { name: "Remove" }));

  await expect.poll(() => posts.last()).toEqual({ intent: "remove" });
  await expect.poll(() => screen.queryByRole("dialog")).toBeNull();
});

it("does nothing when they change their mind", async () => {
  const posts = recordPosts();
  const { user } = renderRoute({ default: Page }, { action: posts.action });

  await user.click(await screen.findByRole("button", { name: "Cancel" }));

  await expect.poll(() => screen.queryByRole("dialog")).toBeNull();
  expect(posts.last()).toBeUndefined();
});

it("goes on with y, and not while it is held with another key", async () => {
  const posts = recordPosts();
  renderRoute({ default: Page }, { action: posts.action });

  await screen.findByRole("dialog");
  expect(document.querySelector("[data-strata-confirm]")).not.toBeNull();
  fireEvent.keyDown(window, { key: "y", ctrlKey: true });
  fireEvent.keyDown(window, { key: "x" });
  expect(screen.getByRole("dialog")).toBeVisible();
  fireEvent.keyDown(window, { key: "y" });

  await expect.poll(() => posts.last()).toEqual({ intent: "remove" });
});

it("does nothing with n", async () => {
  const posts = recordPosts();
  renderRoute({ default: Page }, { action: posts.action });

  await screen.findByRole("dialog");
  fireEvent.keyDown(window, { key: "n" });

  await expect.poll(() => screen.queryByRole("dialog")).toBeNull();
  expect(posts.last()).toBeUndefined();
});

it("goes on only once the name is typed, where it asks for that", async () => {
  const posts = recordPosts();
  const { user } = renderRoute(
    { default: () => <Page typeFirst="Bonny" /> },
    { action: posts.action },
  );

  const box = await screen.findByLabelText("Type “Bonny” to go on");
  const remove = screen.getByRole("button", { name: "Remove" });
  expect(remove).toBeDisabled();
  await user.type(box, "Bonn");
  expect(remove).toBeDisabled();
  // Its letters are only letters then.
  await user.type(box, "y");
  expect(posts.last()).toBeUndefined();
  await user.click(remove);

  await expect.poll(() => posts.last()).toEqual({ intent: "remove" });
});
