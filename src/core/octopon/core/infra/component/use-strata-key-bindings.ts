import type { StrataKeyBindings } from "#/core/infra/strata/strata-key-bindings";
import { DEFAULT_KEY_BINDINGS } from "#/core/infra/strata/strata-key-defaults";

/**
 * The keys of the keyboard actions. They are the same for everybody, until
 * people can choose their own.
 */
export function useStrataKeyBindings(): StrataKeyBindings {
  return DEFAULT_KEY_BINDINGS;
}
