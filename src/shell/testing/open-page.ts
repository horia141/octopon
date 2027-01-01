// Opens a page of the apps in a test: what its file has, and then what its script does.
import { readFileSync } from "node:fs";
import path from "node:path";

import { vi } from "vitest";

const PAGES_DIR = path.resolve(import.meta.dirname, "../pages");

/** Opens it, and gives the place that it can go somewhere else from. */
export async function openPage(name: "index" | "error", search = "") {
  const html = readFileSync(path.join(PAGES_DIR, `${name}.html`), "utf-8");
  // Without its head, whose style sheet is not there in a test.
  document.body.innerHTML = /<body>(.*)<\/body>/su.exec(html)![1];

  const location = { search, href: "", replace: vi.fn() };
  vi.stubGlobal("location", location);
  // A script runs each time that its page is opened.
  vi.resetModules();
  await (name === "index"
    ? import("#/shell/pages/index")
    : import("#/shell/pages/error"));
  return location;
}
