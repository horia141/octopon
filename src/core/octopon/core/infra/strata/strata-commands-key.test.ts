import { describe, expect, it } from "vitest";

import { KeyboardAction } from "#/core/infra/strata/keyboard-action";
import { isStrataCommandsEnterKey } from "#/core/infra/strata/strata-commands-key";
import type { StrataKeyEvent } from "#/core/infra/strata/strata-focus-key";
import { DEFAULT_KEY_BINDINGS } from "#/core/infra/strata/strata-key-defaults";

const DEFAULTS = DEFAULT_KEY_BINDINGS;

const press = (
  key: string,
  extra: Partial<StrataKeyEvent> = {},
): StrataKeyEvent => ({
  key,
  ctrlKey: false,
  metaKey: false,
  altKey: false,
  shiftKey: false,
  defaultPrevented: false,
  ...extra,
});

describe("isStrataCommandsEnterKey", () => {
  it("opens on x", () => {
    expect(isStrataCommandsEnterKey(press("x"), false, DEFAULTS)).toBe(true);
  });

  it("opens on the key the user chose, and no longer on x", () => {
    const chosen = { ...DEFAULT_KEY_BINDINGS, [KeyboardAction.COMMANDS]: "g" };
    expect(isStrataCommandsEnterKey(press("g"), false, chosen)).toBe(true);
    expect(isStrataCommandsEnterKey(press("x"), false, chosen)).toBe(false);
  });

  it("stays out of fields and of what something else took", () => {
    expect(isStrataCommandsEnterKey(press("x"), true, DEFAULTS)).toBe(false);
    expect(
      isStrataCommandsEnterKey(
        press("x", { defaultPrevented: true }),
        false,
        DEFAULTS,
      ),
    ).toBe(false);
  });

  it("ignores x with a modifier", () => {
    expect(
      isStrataCommandsEnterKey(press("x", { ctrlKey: true }), false, DEFAULTS),
    ).toBe(false);
    expect(
      isStrataCommandsEnterKey(press("x", { metaKey: true }), false, DEFAULTS),
    ).toBe(false);
  });
});
