import { QuickEditStatus } from "@octopon/webapi-client";
import { act, screen } from "@testing-library/react";
import { useLoaderData } from "react-router";
import { describe, expect, it, vi } from "vitest";

import {
  aQuickEdit,
  anEvent,
  theNews,
} from "#/core/builder/sub/quick_edit/testing/quick-edit";
import { useQuickEditConversation } from "#/core/builder/sub/quick_edit/use-quick-edit-conversation";
import { fakeEventSources } from "#/core/testing/fake-event-source";
import { renderRoute } from "#/core/testing/render";

function Page() {
  const { conversation, isConnected } = useQuickEditConversation(
    "/quick-edits/5",
    useLoaderData(),
  );
  return (
    <p>
      {conversation.quickEdit.status}, {conversation.writing || "nothing"},{" "}
      {isConnected ? "connected" : "gone"}
    </p>
  );
}

const WRITING = { kind: "agent-writing", text: "Hello" };

describe("a conversation as it happens", () => {
  it("shows what comes, and loads the page again once how far it is changes", async () => {
    const sources = fakeEventSources();
    const loader = vi.fn(() => theNews());
    renderRoute({ default: Page }, { loader });
    expect(
      await screen.findByText("working, nothing, connected"),
    ).toBeVisible();
    expect(sources.last().url).toBe("/quick-edits/5/follow");

    act(() =>
      sources.last().send(
        theNews({
          quick_edit: null,
          messages: null,
          events: [anEvent("1-1", WRITING)],
        }),
        "1-1",
      ),
    );
    expect(screen.getByText("working, Hello, connected")).toBeVisible();
    expect(loader).toHaveBeenCalledOnce();

    const quick_edit = aQuickEdit({
      version: 2,
      status: QuickEditStatus.READY,
    });
    act(() => sources.last().send(theNews({ quick_edit })));
    expect(screen.getByText("ready, Hello, connected")).toBeVisible();
    await vi.waitFor(() => expect(loader).toHaveBeenCalledTimes(2));
    expect(sources.last().readyState).not.toBe(2);
  });

  it("follows nothing once it is over", async () => {
    const sources = fakeEventSources();
    renderRoute(
      { default: Page },
      {
        loaderData: theNews({
          quick_edit: aQuickEdit({ status: QuickEditStatus.DISCARDED }),
        }),
      },
    );

    expect(await screen.findByText(/discarded/u)).toBeVisible();
    expect(sources.all).toHaveLength(0);
  });
});
