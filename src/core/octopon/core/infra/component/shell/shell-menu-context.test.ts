import { renderHook } from "@testing-library/react";
import { useContext } from "react";
import { describe, expect, it } from "vitest";

import { ShellMenuContext } from "#/core/infra/component/shell/shell-menu-context";

describe("ShellMenuContext", () => {
  it("offers nothing until a page says what there is", () => {
    expect(
      renderHook(() => useContext(ShellMenuContext)).result.current,
    ).toEqual({ entries: [], ownEntries: [], newEntries: [] });
  });
});
