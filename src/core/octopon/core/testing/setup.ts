// What every TypeScript test runs with: the Testing Library matchers, such as
// `toBeInTheDocument`, and a clean page and fresh fakes after each test.
import "@testing-library/jest-dom/vitest";

import { cleanup } from "@testing-library/react";
import { afterEach, vi } from "vitest";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});
