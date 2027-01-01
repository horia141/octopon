import { screen } from "@testing-library/react";
import { useState } from "react";
import { Form } from "react-router";
import { expect, it } from "vitest";

import { ConfirmDialog } from "#/core/infra/component/confirm-dialog";
import { renderRoute } from "#/core/testing/render";
import { recordPosts } from "#/core/testing/route-page";

function Page() {
  const [open, setOpen] = useState(true);
  return (
    <Form method="post">
      <ConfirmDialog
        open={open}
        onClose={() => setOpen(false)}
        title="Remove Bob?"
        confirm="Remove"
        intent="remove"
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
