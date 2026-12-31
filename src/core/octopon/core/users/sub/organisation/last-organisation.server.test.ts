// @vitest-environment node
import { describe, expect, it } from "vitest";

import { LAST_ORGANISATION_COOKIE_NAME } from "#/core/infra/names";
import {
  loadLastOrganisation,
  saveLastOrganisation,
} from "#/core/users/sub/organisation/last-organisation.server";

function cookiePart(setCookie: string): string {
  return setCookie.split(";")[0];
}

describe("the cookie of the organisation used last", () => {
  it("knows which one it was", async () => {
    const setCookie = await saveLastOrganisation("12", true);

    expect(setCookie.startsWith(`${LAST_ORGANISATION_COOKIE_NAME}=`)).toBe(
      true,
    );
    expect(setCookie).toContain("Path=/;");
    expect(setCookie).toContain("Secure");
    expect(await loadLastOrganisation(cookiePart(setCookie))).toBe("12");
  });

  it("knows of none without a cookie, or with one that makes no sense", async () => {
    expect(await loadLastOrganisation(null)).toBeNull();
    expect(
      await loadLastOrganisation(`${LAST_ORGANISATION_COOKIE_NAME}=nonsense`),
    ).toBeNull();
    expect(
      await loadLastOrganisation(
        cookiePart(await saveLastOrganisation("", false)),
      ),
    ).toBeNull();
  });
});
