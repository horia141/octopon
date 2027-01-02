import { ApiClient } from "@octopon/webapi-client";
import { describe, expect, it, vi } from "vitest";

import {
  followUseCase,
  placeToGoOnFrom,
} from "#/core/infra/follow-use-case.server";

describe("following a use case", () => {
  const client = new ApiClient({
    BASE: "http://webapi",
    TOKEN: "a-token",
    HEADERS: { "X-Front-Door": "web" },
  });

  it("passes on what the web API sends, for who is signed in", async () => {
    const fetched = vi
      .spyOn(globalThis, "fetch")
      .mockResolvedValue(new Response("data: {}\n\n"));
    const { signal } = new AbortController();

    const response = await followUseCase(
      client,
      "/follow-it",
      { a: 1 },
      signal,
    );

    expect(await response.text()).toBe("data: {}\n\n");
    expect(response.headers.get("Content-Type")).toBe("text/event-stream");
    expect(response.headers.get("Cache-Control")).toBe(
      "no-cache, no-transform",
    );
    expect(fetched).toHaveBeenCalledWith("http://webapi/follow-it", {
      method: "POST",
      headers: {
        "X-Front-Door": "web",
        Authorization: "Bearer a-token",
        "Content-Type": "application/json",
        Accept: "text/event-stream",
      },
      body: '{"a":1}',
      signal,
    });
  });

  it("says when that refuses, and nothing of why", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response("secret", { status: 404 }),
    );

    const response = await followUseCase(
      client,
      "/follow-it",
      {},
      new AbortController().signal,
    );

    expect(response.status).toBe(404);
    expect(await response.text()).toBe("");
  });

  it("ends when the web API or the page is gone", async () => {
    const { signal } = new AbortController();
    const follow = () => followUseCase(client, "/follow-it", {}, signal);
    const fetched = vi.spyOn(globalThis, "fetch");

    fetched.mockRejectedValue(new TypeError("fetch failed"));
    expect((await follow()).status).toBe(503);

    let pulls = 0;
    const breaks = new ReadableStream({
      pull(controller) {
        pulls += 1;
        if (pulls === 1) {
          controller.enqueue(new TextEncoder().encode("data: {}"));
        } else {
          controller.error(new Error("aborted"));
        }
      },
    });
    fetched.mockResolvedValue(new Response(breaks));
    expect(await (await follow()).text()).toBe("data: {}");

    const cancel = vi.fn();
    fetched.mockResolvedValue(new Response(new ReadableStream({ cancel })));
    await (await follow()).body?.cancel();
    expect(cancel).toHaveBeenCalled();
  });
});

describe("where to go on from", () => {
  it.each([
    ["nothing", "", {}, null],
    ["what the page says", "?after=1-5", {}, "1-5"],
    ["what the browser knows", "?after=1-5", { "Last-Event-ID": "1-9" }, "1-9"],
  ])("is %s", (_name, search, headers, place) => {
    const request = new Request(`http://localhost/follow${search}`, {
      headers: headers as Record<string, string>,
    });
    expect(placeToGoOnFrom(request)).toBe(place);
  });
});
