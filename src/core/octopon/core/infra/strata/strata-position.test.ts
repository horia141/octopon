import { describe, expect, it } from "vitest";

import {
  strataParentPath,
  strataPosition,
} from "#/core/infra/strata/strata-position";

const PATHS = ["/apps/12", "/apps/7", "/apps/30", "/apps/4"];

describe("strataPosition", () => {
  it("finds where the open item is, in the order shown", () => {
    expect(strataPosition(PATHS, "/apps/30")).toEqual({
      index: 2,
      number: 3,
      total: 4,
      previous: 1,
      next: 3,
    });
  });

  it("has no previous for the first and no next for the last", () => {
    expect(strataPosition(PATHS, "/apps/12")).toMatchObject({
      index: 0,
      previous: null,
      next: 1,
    });
    expect(strataPosition(PATHS, "/apps/4")).toMatchObject({
      index: 3,
      previous: 2,
      next: null,
    });
  });

  it("is null when the page is not at any of them", () => {
    expect(strataPosition(PATHS, "/apps/99")).toBeNull();
    expect(strataPosition([], "/apps/12")).toBeNull();
  });

  it("keeps the item open when a panel under it is open", () => {
    expect(strataPosition(PATHS, "/apps/7/streak/3")).toMatchObject({
      index: 1,
    });
  });

  it("does not take /apps/1 for /apps/12", () => {
    expect(strataPosition(["/apps/1", "/apps/12"], "/apps/12")).toMatchObject({
      index: 1,
    });
    expect(strataPosition(["/apps/1"], "/apps/12")).toBeNull();
  });

  it("takes the longest path when one is under another", () => {
    expect(
      strataPosition(
        ["/plans/4", "/plans/4/activity/9"],
        "/plans/4/activity/9",
      ),
    ).toMatchObject({ index: 1 });
  });

  it("ignores a trailing slash", () => {
    expect(strataPosition(["/apps/12/"], "/apps/12")).toMatchObject({
      index: 0,
    });
    expect(strataPosition(["/apps/12"], "/apps/12/")).toMatchObject({
      index: 0,
    });
  });

  it("counts only the items under the same path, in a list of several kinds", () => {
    const mixed = [
      "/apps/12",
      "/core/inbox-tasks/5",
      "/apps/7",
      "/core/inbox-tasks/6",
      "/apps/30",
    ];
    // The third app of three, whatever is shown among them.
    expect(strataPosition(mixed, "/apps/30")).toEqual({
      index: 4,
      number: 3,
      total: 3,
      previous: 2,
      next: null,
    });
    expect(strataPosition(mixed, "/core/inbox-tasks/5")).toEqual({
      index: 1,
      number: 1,
      total: 2,
      previous: null,
      next: 3,
    });
  });
});

describe("strataParentPath", () => {
  it("is the path without its last part", () => {
    expect(strataParentPath("/apps/12")).toBe("/apps");
    expect(strataParentPath("/apps/12/")).toBe("/apps");
    expect(strataParentPath("/apps")).toBe("");
  });
});
