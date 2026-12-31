import { describe, expect, it } from "vitest";

import { KeyboardAction } from "#/core/infra/strata/keyboard-action";

describe("KeyboardAction", () => {
  it("names each action once", () => {
    const values = Object.values(KeyboardAction);

    expect(new Set(values).size).toBe(values.length);
    expect(values).toContain("column-next");
  });
});
