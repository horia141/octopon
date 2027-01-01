import { afterEach, describe, expect, it, vi } from "vitest";

import { startPage } from "#/shell/lib/start-page";

/** A device that is set to light or dark, and can be switched. */
function stubDevice(light: boolean) {
  const media = Object.assign(new EventTarget(), { matches: light });
  vi.stubGlobal("matchMedia", () => media);
  return {
    switchTo(nowLight: boolean) {
      media.matches = nowLight;
      media.dispatchEvent(new Event("change"));
    },
  };
}

describe("a page of the apps themselves", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("has the name of the product", () => {
    stubDevice(false);
    document.body.innerHTML = "<h1 data-name></h1><p>Hi</p>";

    startPage();

    expect(document.body.textContent).toBe("The ProductHi");
    expect(document.title).toBe("The Product");
  });

  it("has the colors of the web UI, and is light or dark as the device is", () => {
    const device = stubDevice(true);

    startPage();

    expect(document.head.innerHTML).toContain("--strata-ground:");
    expect(document.documentElement.dataset.colorScheme).toBe("light");
    device.switchTo(false);
    expect(document.documentElement.dataset.colorScheme).toBe("dark");
  });
});
