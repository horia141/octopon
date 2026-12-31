/** The timezone the browser is in, or UTC where it does not know. */
export function guessTimezone(): string {
  const timezone = Intl.DateTimeFormat().resolvedOptions().timeZone;
  return timezone === undefined || timezone === "Etc/Unknown"
    ? "UTC"
    : timezone;
}

/** The timezones to choose from, with the one that somebody has. */
export function allTimezones(current: string): string[] {
  // Not every browser lists UTC, and one can stop to list an old name.
  return [
    ...new Set(["UTC", current, ...Intl.supportedValuesOf("timeZone")]),
  ].sort();
}
