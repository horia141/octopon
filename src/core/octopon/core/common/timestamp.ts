import type { Timestamp } from "@octopon/webapi-client";

/** The day something is at, as in "Jan 30, 2027", for somebody in this timezone. */
export function dayOf(timestamp: Timestamp, timezone: string): string {
  // In one language, as the server that draws the page first does not know
  // which one the browser is in.
  return new Intl.DateTimeFormat("en-US", {
    dateStyle: "medium",
    timeZone: timezone,
  }).format(new Date(timestamp));
}

/** The same with the time of day, as in "Jan 30, 2027, 9:05 PM". */
export function momentOf(timestamp: Timestamp, timezone: string): string {
  return (
    new Intl.DateTimeFormat("en-US", {
      dateStyle: "medium",
      timeStyle: "short",
      timeZone: timezone,
    })
      .format(new Date(timestamp))
      // Some versions of Node and browsers have a narrow space in it, and others
      // not, so the page would change as it loads.
      .replaceAll("\u202f", " ")
  );
}
