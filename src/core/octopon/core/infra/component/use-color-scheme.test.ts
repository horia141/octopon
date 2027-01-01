import { ColorScheme } from "@octopon/webapi-client";
import { act, renderHook } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { useColorScheme } from "#/core/infra/component/use-color-scheme";

function deviceIs(dark: boolean) {
  const listeners = new Set<() => void>();
  const media = {
    get matches() {
      return dark;
    },
    addEventListener: (_: string, listener: () => void) =>
      listeners.add(listener),
    removeEventListener: (_: string, listener: () => void) =>
      listeners.delete(listener),
  };
  vi.spyOn(window, "matchMedia").mockReturnValue(
    media as unknown as MediaQueryList,
  );
  return (next: boolean) => {
    dark = next;
    listeners.forEach((listener) => listener());
  };
}

describe("useColorScheme", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("follows the device, at once when it changes", () => {
    const change = deviceIs(false);
    const { result } = renderHook(() =>
      useColorScheme(ColorScheme.SYSTEM, "dark"),
    );

    expect(result.current).toBe("light");
    act(() => change(true));
    expect(result.current).toBe("dark");
  });

  it.each([
    [ColorScheme.LIGHT, "light", true],
    [ColorScheme.DARK, "dark", false],
  ])("is %s when somebody picked that", (preference, scheme, deviceIsDark) => {
    deviceIs(deviceIsDark);
    const { result } = renderHook(() => useColorScheme(preference, null));

    expect(result.current).toBe(scheme);
  });
});
