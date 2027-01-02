import { act, fireEvent, render, screen } from "@testing-library/react";
import { useRef } from "react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { useStayAtEnd } from "#/core/infra/component/use-stay-at-end";

function Growing(props: { size: number; startsAtEnd: boolean }) {
  const end = useRef<HTMLDivElement>(null);
  const { isBelow, goToEnd } = useStayAtEnd(end, props.size, props.startsAtEnd);
  return (
    <>
      <div data-strata-scroll data-testid="column">
        <div ref={end} data-testid="end" />
      </div>
      <div data-strata-scroll data-testid="other" />
      {isBelow && <button onClick={goToEnd}>To the end</button>}
    </>
  );
}

describe("staying at the end of something that grows", () => {
  const scrolled = vi.fn();

  beforeEach(() => {
    Element.prototype.scrollIntoView = scrolled;
    vi.stubGlobal("requestAnimationFrame", (run: () => void) => {
      run();
      return 1;
    });
  });

  /** Somebody scrolls, after which the end is there, in a column from 0 to 100. */
  function scrollTo(bottom: number, where = "column") {
    vi.spyOn(
      screen.getByTestId("column"),
      "getBoundingClientRect",
    ).mockReturnValue({ top: 0, bottom: 100 } as DOMRect);
    vi.spyOn(
      screen.getByTestId("end"),
      "getBoundingClientRect",
    ).mockReturnValue({ bottom } as DOMRect);
    fireEvent.scroll(screen.getByTestId(where));
  }

  it("starts there, and follows as long as it is in sight", () => {
    const { rerender } = render(<Growing size={1} startsAtEnd />);
    expect(scrolled).toHaveBeenCalledWith({ block: "end" });

    scrolled.mockClear();
    rerender(<Growing size={2} startsAtEnd />);
    expect(scrolled).toHaveBeenCalledOnce();
    // It grew a little before this could follow.
    scrollTo(120);
    rerender(<Growing size={3} startsAtEnd />);
    expect(scrolled).toHaveBeenCalledTimes(2);
    expect(screen.queryByRole("button")).toBeNull();
  });

  it("leaves who scrolled up where they are, with a way back", () => {
    const { rerender } = render(<Growing size={1} startsAtEnd />);
    scrollTo(500);
    scrolled.mockClear();

    rerender(<Growing size={2} startsAtEnd />);
    expect(scrolled).not.toHaveBeenCalled();
    act(() => screen.getByRole("button").click());
    expect(scrolled).toHaveBeenCalledOnce();
    expect(screen.queryByRole("button")).toBeNull();

    rerender(<Growing size={3} startsAtEnd />);
    expect(scrolled).toHaveBeenCalledTimes(2);
  });

  it("leaves who reads what comes after it too", () => {
    const { rerender } = render(<Growing size={1} startsAtEnd />);
    scrollTo(-50);
    scrolled.mockClear();

    rerender(<Growing size={2} startsAtEnd />);
    expect(scrolled).not.toHaveBeenCalled();
    expect(screen.queryByRole("button")).toBeNull();
  });

  it("starts at the top if told so, and minds only its own column", () => {
    const { rerender } = render(<Growing size={1} startsAtEnd={false} />);
    scrollTo(500, "other");
    rerender(<Growing size={2} startsAtEnd={false} />);

    expect(scrolled).not.toHaveBeenCalled();
    expect(screen.queryByRole("button")).toBeNull();
  });
});
