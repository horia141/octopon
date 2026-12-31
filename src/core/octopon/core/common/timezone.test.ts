// @vitest-environment node
import { describe, expect, it, vi } from "vitest";

import { allTimezones, guessTimezone } from "#/core/common/timezone";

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

describe("the timezones to choose from", () => {
  it("have each one once, UTC and the current one too", () => {
    const all = allTimezones("Mars/Olympus");

    expect(all).toContain("Europe/Bucharest");
    expect(all.filter((it) => it === "UTC")).toHaveLength(1);
    expect(all).toContain("Mars/Olympus");
    expect(allTimezones("Europe/London")).not.toContain("Mars/Olympus");
  });
});
