// What every TypeScript test runs with: the Testing Library matchers, such as
// `toBeInTheDocument`, and a clean page and fresh fakes after each test.
//
// happy-dom gives a button inside a form that form even when the button's
// `form` attribute names another one, and a click submits the wrong form. A
// browser goes by the attribute. The actions a card lends its column's header
// are such buttons: they sit in the panel's form and submit the card's.
//
// A whole page can take more than the second Testing Library waits by default
// to show, the first time a test file renders it and with the other files
// running at the same time. Waiting longer costs a test nothing unless it is
// failing anyway.
import "@testing-library/jest-dom/vitest";

import { cleanup, configure } from "@testing-library/react";
import { afterEach, vi } from "vitest";

configure({ asyncUtilTimeout: 10000 });

if (typeof HTMLButtonElement !== "undefined") {
  const enclosingForm = Object.getOwnPropertyDescriptor(
    HTMLButtonElement.prototype,
    "form",
  )!.get!;
  Object.defineProperty(HTMLButtonElement.prototype, "form", {
    configurable: true,
    get(this: HTMLButtonElement) {
      const id = this.getAttribute("form");
      if (id === null) {
        return enclosingForm.call(this);
      }
      return this.isConnected ? this.ownerDocument.getElementById(id) : null;
    },
  });
}

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  // Back to what each `vi.fn` was made with: the fake API client fails on any
  // call again, until the next test says what it returns.
  vi.resetAllMocks();
});
