// @vitest-environment node
import { renderToStaticMarkup } from "react-dom/server";
import { createRoutesStub } from "react-router";
import { describe, expect, it, vi } from "vitest";

import Root, { Layout, links, loader, meta } from "~/root";

vi.mock("@octopon/core/config-server", () => ({
  GLOBAL_PROPERTIES: { publicName: "The Product" },
}));
vi.mock("react-router", async (importOriginal) => ({
  ...(await importOriginal<object>()),
  Links: () => null,
  Meta: () => null,
  Scripts: () => null,
  ScrollRestoration: () => null,
}));

describe("the root of the web UI", () => {
  it("is titled after the product", async () => {
    expect(meta({ loaderData: await loader() })).toEqual([
      { title: "The Product" },
    ]);
    // When the loader itself failed.
    expect(meta({})).toEqual([{ title: undefined }]);
  });

  it("keeps the browser from asking for an icon", () => {
    expect(links()).toEqual([{ rel: "icon", href: "data:," }]);
  });

  it("puts each page in a document in English", () => {
    const Site = createRoutesStub([
      { Component: Root, children: [{ index: true, Component: () => "Hi" }] },
    ]);

    const html = renderToStaticMarkup(
      <Layout>
        <Site />
      </Layout>,
    );

    expect(html).toMatch(/^<html lang="en">/u);
    expect(html).toContain("<body>Hi</body>");
  });
});
