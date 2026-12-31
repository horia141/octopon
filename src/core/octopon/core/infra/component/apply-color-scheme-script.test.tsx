import { render } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { ApplyColorSchemeScript } from "#/core/infra/component/apply-color-scheme-script";
import { OS_COLOR_SCHEME_COOKIE_NAME } from "#/core/infra/names";

function runOn(device: "dark" | "light", followDevice = true) {
  vi.spyOn(window, "matchMedia").mockReturnValue({
    matches: device === "dark",
  } as MediaQueryList);
  const { container } = render(
    <ApplyColorSchemeScript followDevice={followDevice} />,
  );
  // The script is what the browser runs before the page is drawn.
  new Function(container.querySelector("script")!.innerHTML)();
}

describe("ApplyColorSchemeScript", () => {
  afterEach(() => {
    document.documentElement.removeAttribute("data-color-scheme");
    document.cookie = `${OS_COLOR_SCHEME_COOKIE_NAME}=; Max-Age=0; Path=/`;
  });

  it.each(["dark", "light"] as const)(
    "draws the %s scheme of the device, and keeps it for the server",
    (device) => {
      runOn(device);

      expect(document.documentElement.getAttribute("data-color-scheme")).toBe(
        device,
      );
      expect(document.cookie).toContain(
        `${OS_COLOR_SCHEME_COOKIE_NAME}=${device}`,
      );
    },
  );

  it("leaves the scheme that somebody picked, and still tells the server", () => {
    runOn("light", false);

    expect(document.documentElement).not.toHaveAttribute("data-color-scheme");
    expect(document.cookie).toContain(`${OS_COLOR_SCHEME_COOKIE_NAME}=light`);
  });
});
