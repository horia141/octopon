import { describe, expect, it } from "vitest";

import { strataItemPath } from "#/core/infra/component/layout/strata-item-path";

function item(html: string): HTMLElement {
  const element = document.createElement("li");
  element.innerHTML = html;
  return element;
}

describe("strataItemPath", () => {
  it("is the path of the item's first link", () => {
    expect(
      strataItemPath(
        item(
          '<a href="/app/organisations/12/apps/3?x=1">Groceries</a><a href="/b">B</a>',
        ),
      ),
    ).toBe("/app/organisations/12/apps/3");
  });

  it("is nothing for an item with no link", () => {
    expect(
      strataItemPath(item("<button>Do</button><a>No href</a>")),
    ).toBeNull();
  });
});
