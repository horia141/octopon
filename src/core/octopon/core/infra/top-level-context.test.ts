import { UserRole } from "@octopon/webapi-client";
import { renderHook } from "@testing-library/react";
import { useContext } from "react";
import { describe, expect, it } from "vitest";

import { TopLevelInfoContext } from "#/core/infra/top-level-context";

describe("TopLevelInfoContext", () => {
  it("is about nobody until somebody is signed in", () => {
    expect(
      renderHook(() => useContext(TopLevelInfoContext)).result.current,
    ).toEqual({
      user: {
        ref_id: "",
        name: "",
        email_address: "",
        timezone: "UTC",
        role: UserRole.STANDARD,
      },
      organisations: [],
      organisation: null,
    });
  });
});
