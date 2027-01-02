import { makeApiError } from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { renderRoute } from "@octopon/core/testing/render";
import { loaderArgs } from "@octopon/core/testing/route-args";
import { itExplainsLoadErrors } from "@octopon/core/testing/route-page";
import { signedInPage } from "@octopon/core/testing/signed-in-page";
import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import * as page from "~/routes/app/organisations/$organisationId/apps/$appId/history";

vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

const PATH = "/app/organisations/12/apps/3/history";
const PARAMS = { organisationId: "12", appId: "3" };
const CHANGE = {
  id: "a".repeat(40),
  author: "Ada",
  made_at: "2027-01-30T21:30:00Z",
  title: "Count twice",
  text: "",
};

describe("opening the history", () => {
  it.each([
    ["", 100],
    ["?history[show]=300", 300],
    ["?history[show]=-1", 100],
  ])("with %s asks for the latest %d", async (search, limit) => {
    apiClient.useCase.findAppChanges.mockResolvedValue({
      changes: [CHANGE],
      has_more: true,
    });

    expect(await page.loader(loaderArgs(`${PATH}${search}`, PARAMS))).toEqual({
      organisationId: "12",
      appId: "3",
      changes: [CHANGE],
      hasMore: true,
    });
    expect(apiClient.useCase.findAppChanges).toHaveBeenCalledWith({
      organisation_ref_id: "12",
      app_ref_id: "3",
      limit,
    });
  });

  it("finds nothing in an app that is not there", async () => {
    apiClient.useCase.findAppChanges.mockRejectedValue(makeApiError(404));

    await expect(page.loader(loaderArgs(PATH, PARAMS))).rejects.toMatchObject({
      status: 404,
    });
  });

  it.each([
    ["for older ones", "?history[show]=200", true],
    ["but not for one of them", `/${CHANGE.id}`, false],
  ])("asks again %s", (_name, to, again) => {
    expect(
      page.shouldRevalidate({
        currentUrl: new URL(`http://localhost${PATH}`),
        nextUrl: new URL(`http://localhost${PATH}${to}`),
        currentParams: PARAMS,
        nextParams: PARAMS,
        defaultShouldRevalidate: false,
      } as never),
    ).toBe(again);
  });
});

describe("the history, shown", () => {
  function show(hasMore: boolean) {
    const asked: string[] = [];
    const rendered = renderRoute(page, {
      path: PATH,
      loader: ({ request }) => {
        asked.push(decodeURIComponent(new URL(request.url).search));
        return {
          organisationId: "12",
          appId: "3",
          changes: [CHANGE],
          hasMore,
        };
      },
      wrapper: signedInPage(),
    });
    return { ...rendered, asked };
  }

  it("leads to each change, and says who made it and when", async () => {
    show(false);

    expect(
      await screen.findByRole("link", {
        name: /^Count twice\s*Ada, Jan 30, 2027, 9:30 PM$/u,
      }),
    ).toHaveAttribute("href", `${PATH}/${CHANGE.id}`);
    expect(screen.queryByRole("button", { name: /older/u })).toBeNull();
  });

  it("shows older ones, if there are any", async () => {
    const { user, asked } = show(true);

    await user.click(
      await screen.findByRole("button", { name: "Show older ones" }),
    );

    await expect.poll(() => asked.at(-1)).toBe("?history[show]=200");
  });

  itExplainsLoadErrors(page, {
    path: PATH,
    error: "Something went wrong with opening the history.",
  });
});
