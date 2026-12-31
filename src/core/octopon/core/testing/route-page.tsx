// What the tests of the pages have in common: where a loader or an action goes,
// what a form posts, and what shows when a loader fails.
//
//   const posts = recordPosts();
//   renderRoute(page, { path, loaderData, action: posts.action });
//   await user.click(screen.getByRole("button", { name: "Save" }));
//   expect(posts.last()).toMatchObject({ intent: "update" });
import { screen } from "@testing-library/react";
import type { ActionFunctionArgs } from "react-router";
import { expect, it } from "vitest";

import { type RouteModule, renderRoute } from "#/core/testing/render";

/** Where a loader or an action sends the browser, or `null` when it does not. */
export function locationOf(result: unknown): string | null {
  return result instanceof Response ? result.headers.get("Location") : null;
}

/** A case for a loader that fails. */
export function itExplainsLoadErrors(
  page: RouteModule,
  about: { path: string; error: string },
) {
  it("explains an error from its loader", async () => {
    renderRoute(page, {
      path: about.path,
      loader: () => {
        throw new Response("", { status: 500 });
      },
    });

    expect(await screen.findByText(about.error)).toBeInTheDocument();
  });
}

export interface RecordedPosts {
  // The page's action, which records each post and answers with `answer`.
  action: (args: ActionFunctionArgs) => Promise<unknown>;
  // The fields of each post so far.
  all: Array<Record<string, string>>;
  // The fields of the last post.
  last: () => Record<string, string> | undefined;
}

/**
 * An action for the page that records what each post sends. It answers
 * `answer`, by default that all went well and the page stays: what a real
 * action answers when it does not move on.
 */
export function recordPosts(
  answer: unknown = { theType: "no-error-no-data" },
): RecordedPosts {
  const all: Array<Record<string, string>> = [];
  return {
    all,
    last: () => all[all.length - 1],
    action: async ({ request }) => {
      const fields: Record<string, string> = {};
      for (const [name, value] of await request.formData()) {
        fields[name] = String(value);
      }
      all.push(fields);
      return answer;
    },
  };
}
