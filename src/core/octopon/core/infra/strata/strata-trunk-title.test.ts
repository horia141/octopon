import { describe, expect, it } from "vitest";

import { strataTrunkTitle } from "#/core/infra/strata/strata-trunk-title";

const entries = [
  { label: "Home", to: "/app/organisations/12" },
  { label: "Apps", to: "/app/organisations/12/apps" },
  { label: "Inbox Tasks", to: "/app/organisations/12/core/inbox-tasks" },
];

describe("strataTrunkTitle", () => {
  it("names the entry of the place the trunk is in", () => {
    expect(strataTrunkTitle("/app/organisations/12/apps", entries)).toBe(
      "Apps",
    );
    expect(
      strataTrunkTitle("/app/organisations/12/core/inbox-tasks", entries),
    ).toBe("Inbox Tasks");
  });

  it("takes the longest entry the path is under", () => {
    expect(strataTrunkTitle("/app/organisations/12/apps", entries)).not.toBe(
      "Home",
    );
  });

  it("does not take an entry that only starts the same way", () => {
    expect(strataTrunkTitle("/app/organisations/12/appsx", entries)).toBe(
      "Home",
    );
  });

  it("is the list when no entry covers the path", () => {
    expect(strataTrunkTitle("/elsewhere", entries)).toBe("List");
  });
});
