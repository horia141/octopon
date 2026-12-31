import { describe, expect, it } from "vitest";

import type { StrataKeyEvent } from "#/core/infra/strata/strata-focus-key";
import { DEFAULT_KEY_BINDINGS } from "#/core/infra/strata/strata-key-defaults";
import { strataSplitKeyAction } from "#/core/infra/strata/strata-split-key";

const DEFAULTS = DEFAULT_KEY_BINDINGS;

const key = (
  name: string,
  extra: Partial<StrataKeyEvent> = {},
): StrataKeyEvent => ({
  key: name,
  ctrlKey: false,
  metaKey: false,
  altKey: false,
  shiftKey: false,
  defaultPrevented: false,
  ...extra,
});

describe("strataSplitKeyAction", () => {
  it("splits on c", () => {
    expect(strataSplitKeyAction(key("c"), false, DEFAULTS)).toBe("split");
  });

  it("folds back on shift c", () => {
    expect(
      strataSplitKeyAction(key("C", { shiftKey: true }), false, DEFAULTS),
    ).toBe("fold");
  });

  it("ignores other keys", () => {
    expect(strataSplitKeyAction(key("s"), false, DEFAULTS)).toBeNull();
  });

  it("leaves the key to a field, a dialog or a menu", () => {
    expect(strataSplitKeyAction(key("c"), true, DEFAULTS)).toBeNull();
  });

  it("leaves a key that something else took", () => {
    expect(
      strataSplitKeyAction(
        key("c", { defaultPrevented: true }),
        false,
        DEFAULTS,
      ),
    ).toBeNull();
  });

  it("ignores c with a modifier, so copy stays copy", () => {
    for (const extra of [
      { ctrlKey: true },
      { metaKey: true },
      { altKey: true },
    ]) {
      expect(strataSplitKeyAction(key("c", extra), false, DEFAULTS)).toBeNull();
    }
  });
});
