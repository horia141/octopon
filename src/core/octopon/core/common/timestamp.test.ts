import { expect, it } from "vitest";

import { dayOf, momentOf } from "#/core/common/timestamp";

it.each([
  ["UTC", "Jan 30, 2027"],
  ["Asia/Tokyo", "Jan 31, 2027"],
])("the day of a time in %s is %s", (timezone, day) => {
  expect(dayOf("2027-01-30T21:30:00Z", timezone)).toBe(day);
});

it.each([
  ["UTC", "Jan 30, 2027, 9:30 PM"],
  ["Asia/Tokyo", "Jan 31, 2027, 6:30 AM"],
])("the moment of a time in %s is %s", (timezone, moment) => {
  expect(momentOf("2027-01-30T21:30:00Z", timezone)).toBe(moment);
});
