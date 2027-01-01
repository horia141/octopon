import { expect, it } from "vitest";

import { PushSupport, whyNotOf } from "#/core/notifications/push-support";

it("says why notifications can't be turned on, and is quiet where they can", () => {
  const said = Object.values(PushSupport).map((support) =>
    whyNotOf(support, "The Product"),
  );

  expect(whyNotOf(PushSupport.READY, "The Product")).toBeUndefined();
  expect(said.filter((it) => it?.includes("The Product"))).toHaveLength(5);
  expect(new Set(said).size).toBe(6);
});
