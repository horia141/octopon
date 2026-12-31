import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { StrataBarContext } from "#/core/infra/component/layout/strata-bar-context";
import {
  strataHeaderLeadKey,
  useStrataHeaderSlot,
} from "#/core/infra/component/layout/strata-header-slot";
import { StrataHeaderSlotOutlet } from "#/core/infra/component/layout/strata-header-slot-outlet";

function Reads(props: { columnKey: string }) {
  const slot = useStrataHeaderSlot(props.columnKey);
  return (
    <p>
      {props.columnKey}:{" "}
      {slot === null
        ? "none"
        : `${slot.element.dataset.strataHeaderSlot} folds ${slot.bar?.folded}`}
    </p>
  );
}

describe("StrataHeaderSlotOutlet", () => {
  it("says where a column's header has room, and what its bar folds", () => {
    const { rerender } = render(
      <>
        <StrataBarContext.Provider value={{ folded: 2 }}>
          <StrataHeaderSlotOutlet columnKey="apps" />
          <StrataHeaderSlotOutlet columnKey="apps" lead />
        </StrataBarContext.Provider>
        <Reads columnKey="apps" />
        <Reads columnKey={strataHeaderLeadKey("apps")} />
      </>,
    );

    expect(screen.getByText("apps: apps folds 2")).toBeTruthy();
    expect(screen.getByText("apps#lead: apps#lead folds 2")).toBeTruthy();

    rerender(
      <>
        <Reads columnKey="apps" />
        <Reads columnKey={strataHeaderLeadKey("apps")} />
      </>,
    );
    expect(screen.getByText("apps: none")).toBeTruthy();
    expect(screen.getByText("apps#lead: none")).toBeTruthy();
  });
});
