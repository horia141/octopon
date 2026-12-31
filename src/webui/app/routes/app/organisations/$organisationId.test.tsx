import { makeApiError } from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { renderRoute } from "@octopon/core/testing/render";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { itExplainsLoadErrors } from "@octopon/core/testing/route-page";
import { saveLastOrganisation } from "@octopon/core/users/sub/organisation/last-organisation.server";
import { render, screen } from "@testing-library/react";
import { createRoutesStub } from "react-router";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations/$organisationId";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);
// Under the DOM the tests run in, a response hides its Set-Cookie: the cookie
// is checked where it is made.
vi.mock(
  "@octopon/core/users/sub/organisation/last-organisation.server",
  () => ({ saveLastOrganisation: vi.fn(async () => "the cookie") }),
);
vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: { sessionCookieSecure: true },
}));

const PATH = "/app/organisations/12";
const LOADED = { organisation: { ref_id: "12", name: "Analytical Engines" } };

function load(organisationId: string) {
  return page.loader(
    loaderArgs(`/app/organisations/${organisationId}`, { organisationId }),
  );
}

describe("opening an organisation", () => {
  it("makes it the one that was used last", async () => {
    apiClient.useCase.loadOrganisation.mockResolvedValue(LOADED as never);

    expect((await load("12")).data).toEqual(LOADED);
    expect(apiClient.useCase.loadOrganisation).toHaveBeenCalledWith({
      organisation_ref_id: "12",
    });
    expect(saveLastOrganisation).toHaveBeenCalledWith("12", true);
  });

  it("does not find one that somebody is not in", async () => {
    apiClient.useCase.loadOrganisation.mockRejectedValue(makeApiError(404));

    await expect(load("77")).rejects.toMatchObject({ status: 404 });
    expect(saveLastOrganisation).not.toHaveBeenCalled();
  });

  it("does not find what cannot be one", async () => {
    await expect(load("abc")).rejects.toMatchObject({ status: 404 });
    expect(apiClient.useCase.loadOrganisation).not.toHaveBeenCalled();
  });
});

describe("an organisation, shown", () => {
  it("is called by its name in the path, once that is known", () => {
    const label = (loaderData: unknown) =>
      page.handle.label({ loaderData, pathname: PATH, params: {} });

    expect(label(LOADED)).toBe("Analytical Engines");
    expect(label(undefined)).toBeNull();
  });

  it("is what is in it", async () => {
    const Site = createRoutesStub([
      {
        path: PATH,
        Component: page.default,
        children: [{ path: "apps", Component: () => <p>The apps</p> }],
      },
    ]);
    render(<Site initialEntries={[`${PATH}/apps`]} />);

    expect(await screen.findByText("The apps")).toBeInTheDocument();
  });

  it("says when there is none for them", async () => {
    renderRoute(page, {
      path: PATH,
      loader: () => {
        throw new Response("", { status: 404 });
      },
    });

    expect(
      await screen.findByText(/no such organisation, or you are not in it/u),
    ).toBeInTheDocument();
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with opening the organisation.",
  });
});
