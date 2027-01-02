import type { AppTemplate } from "@octopon/webapi-client";

/** Some templates, by title. */
export const SOME_TEMPLATES: AppTemplate[] = [
  {
    name: "python-cli",
    version: "0.3.0",
    title: "Command line program",
    purpose: "Scripts and tools",
    contents: "A command in Python",
  },
  {
    name: "empty",
    version: "0.4.0",
    title: "Empty",
    purpose: "When no other one fits",
    contents: "Only the documents",
  },
];
