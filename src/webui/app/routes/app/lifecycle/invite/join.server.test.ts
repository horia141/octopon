import { makeApiError } from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import type { ApiClient } from "@octopon/webapi-client";
import { describe, expect, it } from "vitest";

import { joinAfterSigningUp } from "~/routes/app/lifecycle/invite/join.server";

const join = () => joinAfterSigningUp(apiClient as unknown as ApiClient, "i-1");

describe("joining after signing up", () => {
  it("says which organisation they are in", async () => {
    apiClient.useCase.acceptInvite.mockResolvedValue({
      organisation_ref_id: "12",
    });

    expect(await join()).toBe("12");
    expect(apiClient.useCase.acceptInvite).toHaveBeenCalledWith({
      external_id: "i-1",
    });
  });

  it("leaves it to the page of the invite to say what is wrong", async () => {
    apiClient.useCase.acceptInvite.mockRejectedValue(makeApiError(422));

    expect(await join()).toBeNull();
  });

  it("does not hide a bug", async () => {
    apiClient.useCase.acceptInvite.mockRejectedValue(new Error("a bug"));

    await expect(join()).rejects.toThrow("a bug");
  });
});
