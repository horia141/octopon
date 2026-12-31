import { describe, expect, it } from "vitest";

import { strataPhoneTitle } from "#/core/infra/component/shell/strata-phone-title";
import type { StrataCrumb } from "#/core/infra/strata/strata-crumb";

const NAME = "ThoughtForge";

const crumb = (label: string): StrataCrumb => ({ id: label, label, owner: 0 });

describe("strataPhoneTitle", () => {
  it("is the name of the product where there are no parts", () => {
    expect(strataPhoneTitle([], NAME)).toEqual({ trail: "", title: NAME });
  });

  it("is the one part of a list, under the root", () => {
    expect(strataPhoneTitle([crumb("Apps")], NAME)).toEqual({
      trail: "ThoughtForge /",
      title: "Apps",
    });
  });

  it("is the last part, with the one before it above", () => {
    expect(strataPhoneTitle([crumb("Apps"), crumb("Groceries")], NAME)).toEqual(
      {
        trail: "Apps /",
        title: "Groceries",
      },
    );
    expect(
      strataPhoneTitle([crumb("Apps"), crumb("Groceries"), crumb("New")], NAME),
    ).toEqual({ trail: "Groceries /", title: "New" });
  });
});
