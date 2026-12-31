import { afterEach, describe, expect, it } from "vitest";

import { strataHintColumnTitles } from "#/core/infra/component/layout/strata-hint-column-titles";

function placed(id: string, left: number, width: number) {
  const column = document.getElementById(id)!;
  column.getBoundingClientRect = () =>
    ({ left, right: left + width, top: -10 }) as DOMRect;
}

describe("strataHintColumnTitles", () => {
  afterEach(() => {
    document.body.innerHTML = "";
  });

  it("names each column once, in the middle of what is seen of it", () => {
    document.body.innerHTML = `
      <section data-strata-column="apps" id="apps">
        <header data-strata-header><span data-strata-title> Apps </span></header>
        <a id="a"></a><a id="b"></a>
      </section>
      <section data-strata-column="walk" data-strata-column-label="Groceries" id="walk">
        <a id="c"></a>
      </section>
      <section data-strata-column id="untitled"><a id="d"></a></section>`;
    placed("apps", -100, 500);
    placed("walk", 400, 400);
    placed("untitled", 800, 100);
    const elements = ["a", "b", "c", "d"].map((id) =>
      document.getElementById(id)!,
    );

    expect(strataHintColumnTitles(elements)).toEqual([
      { id: "apps", title: "Apps", x: 200, y: 0 },
      { id: "walk", title: "Groceries", x: 600, y: 0 },
    ]);
  });
});
