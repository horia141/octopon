import { act, renderHook } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { useEventSource } from "#/core/infra/component/use-event-source";
import { fakeEventSources } from "#/core/testing/fake-event-source";

describe("hearing what a route sends", () => {
  beforeEach(() => vi.useFakeTimers());
  afterEach(() => vi.useRealTimers());

  function follow(after: string | null) {
    const sources = fakeEventSources();
    const onNews = vi.fn();
    const hook = renderHook(
      (props: { on: boolean; after: string | null }) =>
        useEventSource("/follow", { ...props, onNews }),
      { initialProps: { on: true, after } },
    );
    return { sources, onNews, ...hook };
  }

  it("starts from what the page has, and hands on each of the news", () => {
    const { sources, onNews, rerender } = follow("1-5");
    expect(sources.last().url).toBe("/follow?after=1-5");

    act(() => sources.last().send({ count: 1 }, "1-6"));
    expect(onNews).toHaveBeenCalledWith({ count: 1 });

    // The page has more now, which is not a reason to start over.
    rerender({ on: true, after: "1-6" });
    expect(sources.all).toHaveLength(1);
  });

  it("closes it once there is nothing to hear, and when the page goes", () => {
    const { sources, rerender, unmount } = follow(null);
    const first = sources.last();
    expect(first.url).toBe("/follow");

    rerender({ on: false, after: null });
    expect(first.readyState).toBe(2);
    expect(sources.all).toHaveLength(1);

    rerender({ on: true, after: null });
    unmount();
    expect(sources.last().readyState).toBe(2);
  });

  it("hears nothing while nobody sees the page, and then the rest", () => {
    const visibility = vi.spyOn(document, "visibilityState", "get");
    function turn(state: DocumentVisibilityState) {
      visibility.mockReturnValue(state);
      act(() => void document.dispatchEvent(new Event("visibilitychange")));
    }
    visibility.mockReturnValue("hidden");
    const { sources, unmount } = follow("1-5");
    expect(sources.all).toHaveLength(0);

    turn("visible");
    expect(sources.last().url).toBe("/follow?after=1-5");
    act(() => sources.last().send({}, "1-6"));

    act(() => sources.last().fail(true));
    turn("hidden");
    act(() => vi.advanceTimersByTime(60_000));
    expect(sources.all).toHaveLength(1);

    turn("visible");
    expect(sources.all).toHaveLength(2);
    expect(sources.last().url).toBe("/follow?after=1-6");

    unmount();
    turn("visible");
    expect(sources.all).toHaveLength(2);
    visibility.mockRestore();
  });

  it("asks again after an error, for what comes after what it has", () => {
    const { sources } = follow(null);
    act(() => sources.last().send({}, "1-7"));

    // The browser does it.
    act(() => sources.last().fail(false));
    act(() => vi.advanceTimersByTime(4000));
    expect(sources.all).toHaveLength(1);

    act(() => sources.last().fail(true));
    act(() => vi.advanceTimersByTime(4000));
    expect(sources.all).toHaveLength(2);
    expect(sources.last().url).toBe("/follow?after=1-7");
  });

  it("says that it is not connected only if that takes long", () => {
    const { sources, result } = follow(null);
    act(() => sources.last().open());
    act(() => sources.last().fail(false));
    act(() => vi.advanceTimersByTime(1000));
    act(() => sources.last().open());
    act(() => vi.advanceTimersByTime(20000));
    expect(result.current).toBe(true);

    act(() => sources.last().fail(false));
    act(() => vi.advanceTimersByTime(5000));
    act(() => sources.last().fail(false));
    act(() => vi.advanceTimersByTime(5000));
    expect(result.current).toBe(false);

    act(() => sources.last().open());
    expect(result.current).toBe(true);
  });
});
