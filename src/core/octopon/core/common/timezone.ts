/** The timezone the browser is in, or UTC where it does not know. */
export function guessTimezone(): string {
  const timezone = Intl.DateTimeFormat().resolvedOptions().timeZone;
  return timezone === undefined || timezone === "Etc/Unknown"
    ? "UTC"
    : timezone;
}
