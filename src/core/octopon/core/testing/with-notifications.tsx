// An instance that can send notifications, around a page of it.
//
//   renderRoute(page, { path, wrapper: WithNotifications });
import { OctoponNotificationsBackend } from "@octopon/webapi-client";
import { type ReactNode, useContext } from "react";

import { GlobalPropertiesContext } from "#/core/config-client";

export function WithNotifications(props: { children: ReactNode }) {
  const globalProperties = useContext(GlobalPropertiesContext);
  return (
    <GlobalPropertiesContext.Provider
      value={{
        ...globalProperties,
        notificationsBackend: OctoponNotificationsBackend.PUSH,
      }}
    >
      {props.children}
    </GlobalPropertiesContext.Provider>
  );
}
