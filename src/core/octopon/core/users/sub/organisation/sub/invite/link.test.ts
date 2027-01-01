import { describe, expect, it } from "vitest";

import {
  afterTheWay,
  inviteOnTheWay,
  invitePath,
  withInvite,
} from "#/core/users/sub/organisation/sub/invite/link";

const ID = "6f1c1c57-9d1a-4b57-8f0e-0f6f3f0a1b2c";

describe("the way to an invite", () => {
  it("keeps the invite from page to page", () => {
    const address = withInvite("/app/login", ID);

    expect(inviteOnTheWay(`http://site${address}`)).toBe(ID);
    expect(afterTheWay(ID)).toBe(invitePath(ID));
  });

  it("is only the way to the app without one", () => {
    expect(withInvite("/app/login", null)).toBe("/app/login");
    expect(inviteOnTheWay("http://site/app/login")).toBeNull();
    expect(afterTheWay(null)).toBe("/app");
  });

  it("leads nowhere else, whatever is in the address", () => {
    expect(
      inviteOnTheWay("http://site/app/login?invite=../../elsewhere"),
    ).toBeNull();
  });
});
