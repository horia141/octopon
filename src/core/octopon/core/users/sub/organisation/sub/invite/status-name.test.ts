import { InviteStatus } from "@octopon/webapi-client";
import { expect, it } from "vitest";

import { inviteStatusName } from "#/core/users/sub/organisation/sub/invite/status-name";

it("each status has a name of its own", () => {
  expect(Object.values(InviteStatus).map(inviteStatusName).sort()).toEqual([
    "Expired",
    "Pending",
    "Revoked",
    "Used",
  ]);
});
