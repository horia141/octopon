import { apiClient } from "@octopon/core/testing/fake-api-client";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { describe, expect, it, vi } from "vitest";

import { loader } from "~/routes/app/organisations/$organisationId/apps/$appId/quick-edits/$quickEditId/follow";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
const followUseCase = vi.hoisted(() => vi.fn());
vi.mock(
  import("@octopon/core/infra/follow-use-case.server"),
  async (original) => ({ ...(await original()), followUseCase }),
);

const PATH = "/app/organisations/12/apps/3/quick-edits/5/follow?after=1-7";

describe("following a quick edit", () => {
  it("goes on from what the page has", async () => {
    const answer = new Response("data: {}");
    followUseCase.mockResolvedValue(answer);
    const args = loaderArgs(PATH, { organisationId: "12", quickEditId: "5" });

    expect(await loader(args)).toBe(answer);
    expect(followUseCase).toHaveBeenCalledWith(
      apiClient,
      "/follow-quick-edit",
      { organisation_ref_id: "12", ref_id: "5", after: "1-7" },
      args.request.signal,
    );
  });

  it("finds nothing at the address of none", async () => {
    await expect(loader(loaderArgs(PATH))).rejects.toMatchObject({
      status: 404,
    });
  });
});
