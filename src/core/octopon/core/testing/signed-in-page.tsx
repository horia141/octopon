// What is around a page of somebody who is signed in: who they are, and a column
// that the page is in, whose header has the buttons of its first card.
//
//   renderRoute(page, { path, loaderData, wrapper: signedInPage() });
import { UserRole } from "@octopon/webapi-client";
import type { ComponentType, ReactNode } from "react";

import {
  type StrataColumnsApi,
  StrataColumnsContext,
} from "#/core/infra/component/layout/strata-columns-context";
import {
  type TopLevelInfo,
  TopLevelInfoContext,
} from "#/core/infra/top-level-context";

const ADA: TopLevelInfo = {
  user: {
    ref_id: "1",
    name: "Ada",
    email_address: "ada@example.com",
    timezone: "Europe/London",
    role: UserRole.STANDARD,
  },
  organisations: [],
  organisation: null,
};

const ONE_COLUMN: StrataColumnsApi = {
  columnFor: (level) => ({
    key: String(level),
    kind: "route",
    state: "full",
    left: 0,
    width: 600,
    contentWidth: 600,
    units: 2,
    focused: true,
    alone: true,
    fullScreen: false,
    subject: 0,
    inFocusedSubject: true,
  }),
  focus: () => {},
  focusAt: () => {},
  focusRoute: () => {},
  focusColumn: () => {},
  splits: [],
  registerSplit: () => () => {},
  splitHost: () => null,
  slots: [],
  offsetLeft: 0,
  animate: false,
  phone: false,
  position: { index: 0, count: 1 },
  focusOut: () => false,
  focusIn: () => false,
  canResizeColumn: () => false,
  resizeColumn: () => false,
  resetColumnSize: () => {},
  isColumnResized: () => false,
};

/** The wrapper of a page of Ada, unless told otherwise. */
export function signedInPage(
  info: Partial<TopLevelInfo> = {},
): ComponentType<{ children: ReactNode }> {
  const topLevelInfo = { ...ADA, ...info };
  return function SignedInPage(props: { children: ReactNode }) {
    return (
      <TopLevelInfoContext.Provider value={topLevelInfo}>
        <StrataColumnsContext.Provider value={ONE_COLUMN}>
          {props.children}
        </StrataColumnsContext.Provider>
      </TopLevelInfoContext.Provider>
    );
  };
}
