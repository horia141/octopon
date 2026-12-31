import type { KeyboardAction } from "#/core/infra/strata/keyboard-action";
import type { StrataKeyEvent } from "#/core/infra/strata/strata-focus-key";
import { strataKeyBindingOfEvent } from "#/core/infra/strata/strata-key-binding";

/** The key or combination of keys of every keyboard action. */
export type StrataKeyBindings = Record<KeyboardAction, string>;

/** Whether a key press is the key of an action, and nothing else held. */
export function strataKeyIs(
  bindings: StrataKeyBindings,
  action: KeyboardAction,
  event: StrataKeyEvent,
): boolean {
  return strataKeyBindingOfEvent(event) === bindings[action];
}

/**
 * Which of `actions` a key press is the key of, if any, and whatever else the
 * key may be for.
 */
export function strataKeyActionOf(
  bindings: StrataKeyBindings,
  actions: readonly KeyboardAction[],
  event: StrataKeyEvent,
): KeyboardAction | null {
  const binding = strataKeyBindingOfEvent(event);
  if (binding === null) {
    return null;
  }
  return actions.find((action) => bindings[action] === binding) ?? null;
}
