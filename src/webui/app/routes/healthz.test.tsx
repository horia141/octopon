// @vitest-environment node
import { describe, expect, it } from "vitest";

import { loader } from "~/routes/healthz";

describe("the health check of the web UI", () => {
  it("says OK", async () => {
    const response = await loader();

    expect(response.status).toBe(200);
    expect(await response.json()).toBe("OK");
  });
});
