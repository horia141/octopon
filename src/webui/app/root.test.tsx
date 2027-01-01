// @vitest-environment node
import {
  DEVICE_COOKIE_NAME,
  OS_COLOR_SCHEME_COOKIE_NAME,
} from "@octopon/core/infra/names";
import { makeApiError } from "@octopon/core/testing/api-error";
import { apiClient } from "@octopon/core/testing/fake-api-client";
import { ColorScheme } from "@octopon/webapi-client";
import { renderToStaticMarkup } from "react-dom/server";
import {
  createStaticHandler,
  createStaticRouter,
  StaticRouterProvider,
} from "react-router";
import { describe, expect, it, vi } from "vitest";

import Root, {
  ErrorBoundary,
  Layout,
  links,
  loader,
  meta,
  shouldRevalidate,
} from "~/root";

vi.mock("@octopon/core/config-server", () => ({
  GLOBAL_PROPERTIES: { publicName: "The Product", version: "1.2.3" },
}));
vi.mock("react-router", async (importOriginal) => ({
  ...(await importOriginal<object>()),
  Links: () => null,
  Meta: () => null,
  Scripts: () => null,
  ScrollRestoration: () => null,
}));

vi.mock("~/logic/config.server", () => ({
  SERVICE_PROPERTIES: { sessionCookieSecure: true },
}));
vi.mock(
  "@octopon/core/infra/api-clients.server",
  () => import("@octopon/core/testing/fake-api-clients-server"),
);

function argsOf(request: Request) {
  return { request, url: new URL(request.url) } as Parameters<typeof loader>[0];
}

/** The document that the server gives for a page, as the site is put together. */
async function open(
  options: { headers?: HeadersInit; path?: string } = {},
): Promise<string> {
  const routes = [
    {
      id: "root",
      loader: () => loader(argsOf(request)),
      element: (
        <Layout>
          <Root />
        </Layout>
      ),
      errorElement: (
        <Layout>
          <ErrorBoundary />
        </Layout>
      ),
      children: [{ index: true, element: "Hi" }],
    },
  ];
  const request = new Request(`http://site${options.path ?? "/"}`, {
    headers: options.headers,
  });
  const handler = createStaticHandler(routes);
  const context = await handler.query(request);
  if (context instanceof Response) {
    throw new Error("The page was not expected to redirect");
  }
  return renderToStaticMarkup(
    <StaticRouterProvider
      router={createStaticRouter(handler.dataRoutes, context)}
      context={context}
      hydrate={false}
    />,
  );
}

describe("the root of the web UI", () => {
  it("is titled after the product", async () => {
    const { data } = await loader(argsOf(new Request("http://site/")));

    expect(meta({ loaderData: data })).toEqual([{ title: "The Product" }]);
    // When the loader itself failed.
    expect(meta({})).toEqual([{ title: undefined }]);
  });

  it("serves the fonts itself, and keeps the browser from asking for an icon", () => {
    const all = links();

    expect(all.filter(({ rel }) => rel === "stylesheet")).toHaveLength(8);
    expect(all.filter(({ href }) => /^https?:/u.test(href))).toEqual([]);
    expect(all).toContainEqual({ rel: "icon", href: "data:," });
  });

  it("puts each page in a document in English", async () => {
    const html = await open();

    expect(html).toMatch(/^<html lang="en"/u);
    expect(html).toMatch(/<body>.*Hi.*<\/body>/u);
  });

  it("stays at its size when a field is tapped on an iPhone", async () => {
    expect(await open()).toMatch(/name="viewport"[^>]*user-scalable=no/u);
  });

  it("is drawn in the scheme the device had last, and dark before that", async () => {
    expect(await open()).toContain('data-color-scheme="dark"');
    expect(
      await open({
        headers: { Cookie: `${OS_COLOR_SCHEME_COOKIE_NAME}=light` },
      }),
    ).toContain('data-color-scheme="light"');
  });

  it("is as the user has it, on the pages for who is signed in", async () => {
    apiClient.useCase.loadWebUiSettings.mockResolvedValue({
      web_ui_settings: {
        color_scheme: ColorScheme.LIGHT,
        use_expanded_rail: true,
      },
    } as never);

    expect(
      await loader(argsOf(new Request("http://site/app/account"))),
    ).toMatchObject({ data: { colorScheme: "light", useExpandedRail: true } });
    expect(
      await loader(argsOf(new Request("http://site/app/lifecycle/login"))),
    ).toMatchObject({
      data: { colorScheme: "system", useExpandedRail: false },
    });
  });

  it("does without that when nobody is signed in", async () => {
    apiClient.useCase.loadWebUiSettings.mockRejectedValue(makeApiError(401));

    expect(await loader(argsOf(new Request("http://site/app")))).toMatchObject({
      data: { colorScheme: "system", useExpandedRail: false },
    });
  });

  it("gives a browser an id on the way to the app, before anybody signs in", async () => {
    const cookieOf = async (path: string, headers: HeadersInit = {}) => {
      const request = new Request(`http://site${path}`, { headers });
      const { init } = await loader(argsOf(request));
      return new Headers(init?.headers).get("Set-Cookie");
    };

    const given = await cookieOf("/app/lifecycle/login");

    expect(given).toMatch(new RegExp(`^${DEVICE_COOKIE_NAME}=`, "u"));
    expect(
      await cookieOf("/app/lifecycle/login", { Cookie: given!.split(";")[0] }),
    ).toBeNull();
    expect(await cookieOf("/")).toBeNull();
  });

  it("looks at that again when somebody gets to those pages", () => {
    const go = (from: string, to: string) =>
      shouldRevalidate({
        currentUrl: new URL(from, "http://site"),
        nextUrl: new URL(to, "http://site"),
        defaultShouldRevalidate: false,
      } as Parameters<typeof shouldRevalidate>[0]);

    expect(go("/app/lifecycle/login", "/app")).toBe(true);
    expect(go("/app", "/app/account")).toBe(false);
  });

  it("says when there is nothing at an address", async () => {
    const html = await open({ path: "/nowhere" });

    expect(html).toMatch(/^<html lang="en"/u);
    expect(html).toContain("There is nothing at this address.");
  });
});
