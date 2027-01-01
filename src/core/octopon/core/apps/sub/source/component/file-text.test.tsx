import { screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { FileText } from "#/core/apps/sub/source/component/file-text";
import { renderWithProviders } from "#/core/testing/render";

describe("the text of a file", () => {
  it.each([
    ["one line", "a", "1"],
    ["several lines", "a\n\n  b", "1\n2\n3"],
    ["a line that ends", "a\nb\n", "1\n2"],
    ["lines from Windows", "a\r\nb\r\n", "1\n2"],
    ["an empty line at the end", "a\n\n", "1\n2"],
  ])("has the number of each line: %s", (_name, text, numbers) => {
    renderWithProviders(<FileText text={text} />);

    const [left, right] = screen.getByRole("region", { name: "Text" }).children;
    expect(left.textContent).toBe(numbers);
    expect(right.textContent).toBe(text);
  });
});
