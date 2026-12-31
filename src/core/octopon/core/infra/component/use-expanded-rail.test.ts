import { act, renderHook } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import {
  readExpandedRail,
  useExpandedRail,
} from "#/core/infra/component/use-expanded-rail";

describe("the width of the menu", () => {
  it("is narrow to start with", () => {
    expect(readExpandedRail(null)).toBe(false);
    expect(readExpandedRail("other=true; _octopon_expanded_rail=false")).toBe(
      false,
    );
  });

  it("is kept in the browser", () => {
    const { result } = renderHook(() => useExpandedRail(false));

    act(() => result.current[1]());
    expect(result.current[0]).toBe(true);
    expect(readExpandedRail(document.cookie)).toBe(true);

    act(() => result.current[1]());
    expect(result.current[0]).toBe(false);
    expect(readExpandedRail(document.cookie)).toBe(false);
  });
});
