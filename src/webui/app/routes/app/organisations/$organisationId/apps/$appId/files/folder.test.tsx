import { render } from "@testing-library/react";
import { expect, it } from "vitest";

import AppFolder from "~/routes/app/organisations/$organisationId/apps/$appId/files/folder";

it("leaves it to the list around it to show the folder", () => {
  expect(render(<AppFolder />).container).toBeEmptyDOMElement();
});
