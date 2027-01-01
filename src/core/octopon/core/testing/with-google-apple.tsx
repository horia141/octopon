// An instance where people can sign in with Google and Apple, around a page of it.
//
//   renderRoute(page, { path, wrapper: WithGoogleApple });
import { OctoponAuthProvider } from "@octopon/webapi-client";
import { type ReactNode, useContext } from "react";

import { GlobalPropertiesContext } from "#/core/config-client";

export function WithGoogleApple(props: { children: ReactNode }) {
  const globalProperties = useContext(GlobalPropertiesContext);
  return (
    <GlobalPropertiesContext.Provider
      value={{
        ...globalProperties,
        authProvider: OctoponAuthProvider.LOCAL_GOOGLE_APPLE,
      }}
    >
      {props.children}
    </GlobalPropertiesContext.Provider>
  );
}
