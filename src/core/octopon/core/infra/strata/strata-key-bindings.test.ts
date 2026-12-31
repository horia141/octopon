import { describe, expect, it } from "vitest";

import { KeyboardAction } from "#/core/infra/strata/keyboard-action";
import type { StrataKeyEvent } from "#/core/infra/strata/strata-focus-key";
import {
  strataKeyActionOf,
  strataKeyIs,
} from "#/core/infra/strata/strata-key-bindings";
import { DEFAULT_KEY_BINDINGS } from "#/core/infra/strata/strata-key-defaults";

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

describe("strataKeyIs", () => {
  const bindings = { ...DEFAULT_KEY_BINDINGS, [KeyboardAction.FIND]: "Ctrl+/" };

  it("matches the key and the modifiers together", () => {
    expect(
      strataKeyIs(bindings, KeyboardAction.FIND, press("/", { ctrlKey: true })),
    ).toBe(true);
    expect(strataKeyIs(bindings, KeyboardAction.FIND, press("/"))).toBe(false);
    expect(
      strataKeyIs(
        bindings,
        KeyboardAction.FIND,
        press("/", { ctrlKey: true, altKey: true }),
      ),
    ).toBe(false);
  });

  it("no longer matches the default once it is changed", () => {
    expect(strataKeyIs(bindings, KeyboardAction.FIND, press("f"))).toBe(false);
  });
});

describe("strataKeyActionOf", () => {
  const bindings = DEFAULT_KEY_BINDINGS;

  it("finds the action among the ones asked about", () => {
    expect(
      strataKeyActionOf(
        bindings,
        [KeyboardAction.NEXT, KeyboardAction.PREVIOUS],
        press("k"),
      ),
    ).toBe(KeyboardAction.PREVIOUS);
  });

  it("is null for a key of an action not asked about", () => {
    expect(
      strataKeyActionOf(bindings, [KeyboardAction.NEXT], press("k")),
    ).toBeNull();
  });

  it("is null for a modifier on its own", () => {
    expect(
      strataKeyActionOf(bindings, [KeyboardAction.NEXT], press("Shift")),
    ).toBeNull();
  });
});
