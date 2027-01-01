import { createContext } from "react";

import type { ServicePropertiesServer } from "~/logic/config.server";

/** What the phone asks Google as. Anybody can know these. */
export interface NativeSignInConfig {
  googleWebClientId: string;
  googleIosClientId: string;
}

/** What only the web UI has, as far as a browser may know it. */
export interface ServicePropertiesClient {
  nativeSignIn: NativeSignInConfig;
}

export const ServicePropertiesContext = createContext<ServicePropertiesClient>({
  nativeSignIn: {
    googleWebClientId: "FAKE-FAKE",
    googleIosClientId: "FAKE-FAKE",
  },
});

// Names each one, so that what is added for the server is not sent to browsers.
export function serverToClientServiceProperties(
  servicePropertiesServer: ServicePropertiesServer,
): ServicePropertiesClient {
  return { nativeSignIn: servicePropertiesServer.nativeSignIn };
}
