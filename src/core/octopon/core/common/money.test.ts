import { describe, expect, it } from "vitest";

import { usdOf } from "#/core/common/money";

describe("an amount of dollars", () => {
  it.each([
    [0, "$0.00"],
    [0.006, "$0.01"],
    [1234.5, "$1,234.50"],
  ])("of %d is %s", (amount, text) => {
    expect(usdOf(amount)).toBe(text);
  });
});
