import { renderHook } from "@testing-library/react";
import { expect, it } from "vitest";

import { useStrataKeyBindings } from "#/core/infra/component/use-strata-key-bindings";
import { DEFAULT_KEY_BINDINGS } from "#/core/infra/strata/strata-key-defaults";

it("gives everybody the same keys", () => {
  const { result } = renderHook(() => useStrataKeyBindings());

  expect(result.current).toBe(DEFAULT_KEY_BINDINGS);
});
