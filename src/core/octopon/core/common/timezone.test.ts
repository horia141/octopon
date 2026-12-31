// @vitest-environment node
import { describe, expect, it, vi } from "vitest";

import { guessTimezone } from "#/core/common/timezone";

function browserSays(timeZone: string | undefined) {
  vi.spyOn(Intl, "DateTimeFormat").mockImplementation(function () {
    return { resolvedOptions: () => ({ timeZone }) } as Intl.DateTimeFormat;
  });
}

describe("guessTimezone", () => {
  it("is where the browser is", () => {
    browserSays("Europe/Bucharest");
    expect(guessTimezone()).toBe("Europe/Bucharest");
  });

  it.each(["Etc/Unknown", undefined])("is UTC for %s", (timezone) => {
    browserSays(timezone);
    expect(guessTimezone()).toBe("UTC");
  });
});
