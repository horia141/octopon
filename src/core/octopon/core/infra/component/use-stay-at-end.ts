import {
  type RefObject,
  useCallback,
  useEffect,
  useRef,
  useState,
} from "react";

// How far below the edge the end can be and still count as seen.
const CLOSE_PX = 48;

/**
 * Keeps the end of something that grows in sight, for as long as it was in sight before it grew.
 * Who scrolled up to read something stays there, and can go back with `goToEnd`.
 *
 * `end` is the last element of it. `size` is anything that changes each time that it grows.
 */
export function useStayAtEnd(
  end: RefObject<HTMLElement | null>,
  size: unknown,
  startsAtEnd: boolean,
): { isBelow: boolean; goToEnd: () => void } {
  // Whether it is in sight, and whether it is further down.
  const isSeen = useRef(startsAtEnd);
  const [isBelow, setIsBelow] = useState(false);

  const goToEnd = useCallback(() => {
    isSeen.current = true;
    setIsBelow(false);
    end.current?.scrollIntoView({ block: "end" });
  }, [end]);

  useEffect(() => {
    function look(event: Event) {
      const container = end.current?.closest("[data-strata-scroll]");
      if (!container || event.target !== container) {
        return;
      }
      const edge = container.getBoundingClientRect();
      const { bottom } = (end.current as HTMLElement).getBoundingClientRect();
      const below = bottom > edge.bottom + CLOSE_PX;
      isSeen.current = !below && bottom >= edge.top;
      setIsBelow(below);
    }

    // What scrolls can change, when it is moved to a column of its own. These events do not
    // bubble.
    document.addEventListener("scroll", look, true);
    return () => document.removeEventListener("scroll", look, true);
  }, [end]);

  // The column goes back to where it was the last time that it was open, after which this has
  // the last word.
  useEffect(() => {
    if (!startsAtEnd) {
      return;
    }
    const frame = requestAnimationFrame(goToEnd);
    return () => cancelAnimationFrame(frame);
  }, [startsAtEnd, goToEnd]);

  useEffect(() => {
    if (isSeen.current) {
      end.current?.scrollIntoView({ block: "end" });
    }
  }, [end, size]);

  return { isBelow, goToEnd };
}
