import { QuickEditStatus } from "@octopon/webapi-client";
import { describe, expect, it } from "vitest";

import {
  isAgentAtIt,
  isQuickEditOver,
  quickEditStatusName,
} from "#/core/builder/sub/quick_edit/status";

describe("how far a quick edit is", () => {
  it.each([
    [QuickEditStatus.WAITING, "Waiting to start", "at it"],
    [QuickEditStatus.WORKING, "Working", "at it"],
    [QuickEditStatus.ASKING, "Has a question", "at it"],
    [QuickEditStatus.READY, "Ready", "open"],
    [QuickEditStatus.STOPPED, "Paused", "open"],
    [QuickEditStatus.AT_LIMIT, "Paused", "open"],
    [QuickEditStatus.FAILED, "Failed", "open"],
    [QuickEditStatus.ACCEPTED, "Accepted", "over"],
    [QuickEditStatus.DISCARDED, "Discarded", "over"],
  ])("when it is %s", (status, name, what) => {
    expect(quickEditStatusName(status)).toBe(name);
    expect(isAgentAtIt(status)).toBe(what === "at it");
    expect(isQuickEditOver(status)).toBe(what === "over");
  });
});
