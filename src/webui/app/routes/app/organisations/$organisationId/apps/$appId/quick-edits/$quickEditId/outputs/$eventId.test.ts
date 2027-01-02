import {
  makeApiError,
  validationErrorBody,
} from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { describe, expect, it, vi } from "vitest";

import { loader } from "~/routes/app/organisations/$organisationId/apps/$appId/quick-edits/$quickEditId/outputs/$eventId";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const ARGS = loaderArgs(
  "/app/organisations/12/apps/3/quick-edits/5/outputs/1-4",
  { organisationId: "12", quickEditId: "5", eventId: "1-4" },
);

describe("all of something long", () => {
  it("is loaded", async () => {
    apiClient.useCase.loadQuickEditOutput.mockResolvedValue({ output: "All" });

    expect(await loader(ARGS)).toEqual({ output: "All" });
    expect(apiClient.useCase.loadQuickEditOutput).toHaveBeenCalledWith({
      organisation_ref_id: "12",
      ref_id: "5",
      event_id: "1-4",
    });
  });

  it("can be gone, which is no reason to lose the page", async () => {
    apiClient.useCase.loadQuickEditOutput.mockRejectedValue(
      makeApiError(422, validationErrorBody(null, "It is gone")),
    );
    expect(await loader(ARGS)).toMatchObject({
      theType: "some-error-no-data",
      globalError: "It is gone",
    });
  });
});
