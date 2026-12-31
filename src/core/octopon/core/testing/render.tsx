// Rendering a component the way the sites do, for a test.
//
// The component gets the theme, and a data router, so that links, `useFetcher`
// and `useNavigation` work. The returned `user` drives it as a person would:
//
//   const { user } = renderWithProviders(<AppCard app={app} />);
//   await user.click(screen.getByRole("button", { name: "Archive" }));
import { ThemeProvider } from "@mui/material";
import { type RenderResult, render } from "@testing-library/react";
import userEvent, { type UserEvent } from "@testing-library/user-event";
import { type ComponentType, Fragment, type ReactNode } from "react";
import { createRoutesStub } from "react-router";

import { buildStrataTheme } from "#/core/infra/component/strata-theme";

type StubRoute = Parameters<typeof createRoutesStub>[0][number];

export interface RenderOptions {
  // The address the component is shown at, with a query if it reads one.
  path?: string;
  // Other routes that it can link, post or navigate to.
  routes?: StubRoute[];
  // What the page around it gives it, such as a provider of a context.
  wrapper?: ComponentType<{ children: ReactNode }>;
}

export interface RenderWithProvidersResult extends RenderResult {
  user: UserEvent;
}

export function Providers(props: { children: ReactNode }) {
  return (
    <ThemeProvider theme={buildStrataTheme()}>{props.children}</ThemeProvider>
  );
}

/** A route module: its page, and what else React Router takes from it. */
export interface RouteModule {
  default: ComponentType;
  ErrorBoundary?: ComponentType;
}

export interface RenderRouteOptions extends RenderOptions {
  // What the page's loader gives (`useLoaderData`), or a loader that says it.
  loaderData?: unknown;
  loader?: StubRoute["loader"];
  // What a post to the page itself does.
  action?: StubRoute["action"];
}

/**
 * Renders a whole route module, with what its loader gives, and its error
 * boundary for when the loader throws. It shows once the loader is done, so
 * look for it with `findBy...`:
 *
 *   renderRoute(page, { path: PATH, loaderData });
 *   expect(await screen.findByText("Sign in")).toBeInTheDocument();
 */
export function renderRoute(
  module: RouteModule,
  options: RenderRouteOptions = {},
): RenderWithProvidersResult {
  const Page = module.default;
  return renderPage(<Page />, module.ErrorBoundary, {
    ...options,
    loader: options.loader ?? (() => options.loaderData ?? null),
  });
}

export function renderWithProviders(
  ui: ReactNode,
  options: RenderOptions = {},
): RenderWithProvidersResult {
  return renderPage(ui, undefined, options);
}

function renderPage(
  ui: ReactNode,
  ErrorBoundary: ComponentType | undefined,
  options: RenderRouteOptions,
): RenderWithProvidersResult {
  const path = options.path ?? "/";
  const Wrapper = options.wrapper ?? Fragment;
  const Site = createRoutesStub([
    {
      path: path.split("?")[0],
      loader: options.loader,
      action: options.action,
      HydrateFallback: () => null,
      Component: () => (
        <Providers>
          <Wrapper>{ui}</Wrapper>
        </Providers>
      ),
      ErrorBoundary:
        ErrorBoundary &&
        (() => (
          <Providers>
            <ErrorBoundary />
          </Providers>
        )),
    },
    ...(options.routes ?? []),
  ]);
  const user = userEvent.setup();
  return { user, ...render(<Site initialEntries={[path]} />) };
}
