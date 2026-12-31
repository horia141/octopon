import { GLOBAL_PROPERTIES } from "@octopon/core/config-server";
import type { ReactNode } from "react";
import { Links, Meta, Outlet, Scripts, ScrollRestoration } from "react-router";

export async function loader() {
  return { publicName: GLOBAL_PROPERTIES.publicName };
}

export function meta(props: {
  loaderData?: Awaited<ReturnType<typeof loader>>;
}) {
  return [{ title: props.loaderData?.publicName }];
}

export function links() {
  // There is no icon yet, and without this a browser asks for one.
  return [{ rel: "icon", href: "data:," }];
}

export function Layout(props: { children: ReactNode }) {
  return (
    <html lang="en">
      <head>
        <meta charSet="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <Meta />
        <Links />
      </head>
      <body>
        {props.children}
        <ScrollRestoration />
        <Scripts />
      </body>
    </html>
  );
}

export default function Root() {
  return <Outlet />;
}
