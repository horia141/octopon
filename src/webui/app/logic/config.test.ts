import { expect, it } from "vitest";

import { serverToClientServiceProperties } from "~/logic/config";

it("keeps what is only for the server there", () => {
  const nativeSignIn = { googleWebClientId: "web", googleIosClientId: "ios" };

  expect(
    serverToClientServiceProperties({
      webApiServerUrl: "http://webapi:8104",
      webUiUrl: "https://app.example.com",
      sessionCookieSecure: true,
      sessionCookieSecret: "secret",
      nativeSignIn,
    }),
  ).toEqual({ nativeSignIn });
});
