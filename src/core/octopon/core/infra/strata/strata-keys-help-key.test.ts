import { describe, expect, it } from "vitest";

import { KeyboardAction } from "#/core/infra/strata/keyboard-action";
import type { StrataKeyEvent } from "#/core/infra/strata/strata-focus-key";
import { DEFAULT_KEY_BINDINGS } from "#/core/infra/strata/strata-key-defaults";
import { isStrataKeysHelpKey } from "#/core/infra/strata/strata-keys-help-key";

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

describe("isStrataKeysHelpKey", () => {
  it("is the slash", () => {
    expect(isStrataKeysHelpKey(key("/"), false, DEFAULTS)).toBe(true);
    expect(isStrataKeysHelpKey(key("?"), false, DEFAULTS)).toBe(false);
  });

  it("leaves the key to a field, a dialog or a menu", () => {
    expect(isStrataKeysHelpKey(key("/"), true, DEFAULTS)).toBe(false);
  });

  it("leaves a key that something else took", () => {
    expect(
      isStrataKeysHelpKey(
        key("/", { defaultPrevented: true }),
        false,
        DEFAULTS,
      ),
    ).toBe(false);
  });

  it("ignores it with a modifier held", () => {
    for (const extra of [
      { ctrlKey: true },
      { metaKey: true },
      { altKey: true },
    ]) {
      expect(isStrataKeysHelpKey(key("/", extra), false, DEFAULTS)).toBe(false);
    }
  });

  it("leaves the slash to an action the user gave it to", () => {
    const chosen = { ...DEFAULT_KEY_BINDINGS, [KeyboardAction.FIND]: "/" };
    expect(isStrataKeysHelpKey(key("/"), false, chosen)).toBe(false);
  });
});
