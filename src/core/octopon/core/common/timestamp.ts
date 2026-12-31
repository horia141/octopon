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
