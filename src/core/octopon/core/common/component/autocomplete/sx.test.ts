import { describe, expect, it } from "vitest";

import { autocompleteSingleLineSx } from "#/core/common/component/autocomplete/sx";

describe("autocompleteSingleLineSx", () => {
  it("keeps the chosen values of a field on one line", () => {
    expect(
      autocompleteSingleLineSx["& .MuiAutocomplete-inputRoot"].flexWrap,
    ).toBe("nowrap");
  });
});
