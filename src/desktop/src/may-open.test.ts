import { describe, expect, it } from "vitest";

import { mayOpenInside, mayOpenOutside } from "~/may-open";

const WEB_UI = "https://app.example.com";
const PAGE = `${WEB_UI}/app/account`;
const OWN_PAGE = "file:///app/dist/pages/error.html";
const GOOGLE = "https://accounts.google.com/o/oauth2/auth";

describe("what opens inside of the app", () => {
  it.each([
    ["the web UI from a page of ours", `${WEB_UI}/frontdoor`, OWN_PAGE, true],
    ["a page of ours from another", "file:///app/index.html", OWN_PAGE, true],
    ["a file from the web UI", "file:///etc/passwd", PAGE, false],
    ["the web UI from itself", `${WEB_UI}/app`, PAGE, true],
    ["Google, for signing in", GOOGLE, PAGE, true],
    ["Apple, for signing in", "https://appleid.apple.com/auth", PAGE, true],
    ["where Google goes next", "https://sso.example.org/", GOOGLE, true],
    ["the same without https", "http://sso.example.org/", GOOGLE, false],
    ["the web UI from Google", `${WEB_UI}/app`, GOOGLE, true],
    ["another site", "https://example.org/", PAGE, false],
    [
      "one that looks like it",
      "https://app.example.com.evil.org/",
      PAGE,
      false,
    ],
    ["the same host without https", "http://app.example.com/", PAGE, false],
  ])("decides on %s", (_what, to, from, may) => {
    expect(mayOpenInside(to, from, WEB_UI)).toBe(may);
  });
});

describe("what the machine is asked to open", () => {
  it.each([
    ["https://example.org/", true],
    ["http://example.org/", true],
    ["mailto:ada@example.org", true],
    ["file:///etc/passwd", false],
    ["smb://example.org/share", false],
    ["not an address", false],
  ])("for %s: %s", (to, may) => {
    expect(mayOpenOutside(to)).toBe(may);
  });
});
