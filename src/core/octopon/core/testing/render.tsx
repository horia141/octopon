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

export function renderWithProviders(
  ui: ReactNode,
  options: RenderOptions = {},
): RenderWithProvidersResult {
  const path = options.path ?? "/";
  const Wrapper = options.wrapper ?? Fragment;
  const Site = createRoutesStub([
    {
      path: path.split("?")[0],
      Component: () => (
        <Providers>
          <Wrapper>{ui}</Wrapper>
        </Providers>
      ),
    },
    ...(options.routes ?? []),
  ]);
  const user = userEvent.setup();
  return { user, ...render(<Site initialEntries={[path]} />) };
}
