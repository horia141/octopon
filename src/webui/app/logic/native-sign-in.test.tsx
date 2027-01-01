import { FrontDoorInfoContext } from "@octopon/core/infra/frontdoor-info-context";
import { ShellFeature } from "@octopon/core/shell-feature";
import { AppDistribution, AppPlatform, AppShell } from "@octopon/webapi-client";
import { renderHook } from "@testing-library/react";
import type { ReactNode } from "react";
import { describe, expect, it, vi } from "vitest";

import { ServicePropertiesContext } from "~/logic/config";
import { useOauthProviderButtonProps } from "~/logic/native-sign-in";

const { SocialLogin } = vi.hoisted(() => ({
  SocialLogin: { initialize: vi.fn(), login: vi.fn() },
}));
vi.mock("@capgo/capacitor-social-login", () => ({ SocialLogin }));

function propsIn(
  appShell: AppShell,
  appPlatform: AppPlatform,
  shellFeatures: string[],
) {
  return renderHook(useOauthProviderButtonProps, {
    wrapper: (props: { children: ReactNode }) => (
      <FrontDoorInfoContext.Provider
        value={{
          clientVersion: "1.0.0",
          appShell,
          appPlatform,
          appDistribution: AppDistribution.WEB,
          shellFeatures,
        }}
      >
        <ServicePropertiesContext.Provider
          value={{
            nativeSignIn: {
              googleWebClientId: "web",
              googleIosClientId: "ios",
            },
          }}
        >
          {props.children}
        </ServicePropertiesContext.Provider>
      </FrontDoorInfoContext.Provider>
    ),
  }).result.current;
}

function onAPhone(appPlatform = AppPlatform.MOBILE_IOS) {
  return propsIn(AppShell.MOBILE_CAPACITOR, appPlatform, [
    ShellFeature.NATIVE_SIGN_IN,
  ]).nativeSignIn!;
}

describe("how somebody signs in with Google and Apple", () => {
  it.each([
    [AppShell.BROWSER, AppPlatform.MOBILE_IOS],
    [AppShell.DESKTOP_ELECTRON, AppPlatform.DESKTOP_MACOS],
  ])("is on their own page in %s", (appShell, appPlatform) => {
    expect(propsIn(appShell, appPlatform, [])).toEqual({
      disabled: false,
      nativeSignIn: undefined,
    });
  });

  it("is not at all in a mobile app that cannot ask through the phone", () => {
    expect(
      propsIn(AppShell.MOBILE_CAPACITOR, AppPlatform.MOBILE_IOS, []),
    ).toEqual({ disabled: true, nativeSignIn: undefined });
  });

  it.each([
    [AppPlatform.MOBILE_IOS, true],
    [AppPlatform.TABLET_IOS, true],
    [AppPlatform.MOBILE_ANDROID, false],
    [AppPlatform.TABLET_ANDROID, false],
  ])("is through the phone on %s, with Apple: %s", (appPlatform, hasApple) => {
    const { signInWithApple } = onAPhone(appPlatform);

    expect(signInWithApple !== null).toBe(hasApple);
  });
});

describe("asking through the phone", () => {
  it("gives the code of Google, which is for the server", async () => {
    SocialLogin.login.mockResolvedValue({ result: { serverAuthCode: "c" } });

    expect(await onAPhone().signInWithGoogle()).toEqual({
      code: "c",
      userJson: null,
    });
    expect(SocialLogin.initialize).toHaveBeenCalledWith({
      google: {
        webClientId: "web",
        iOSClientId: "ios",
        iOSServerClientId: "web",
        mode: "offline",
      },
    });
  });

  it.each([
    [
      { givenName: "Ada", familyName: null },
      { firstName: "Ada", lastName: "" },
    ],
    [
      { givenName: null, familyName: "L." },
      { firstName: "", lastName: "L." },
    ],
    [{ givenName: null, familyName: null }, null],
  ])("gives the code of Apple, and their name: %j", async (profile, name) => {
    SocialLogin.login.mockResolvedValue({
      result: { authorizationCode: "c", profile },
    });

    const signedIn = await onAPhone().signInWithApple!();

    expect(signedIn?.code).toBe("c");
    expect(JSON.parse(signedIn?.userJson ?? "null")).toEqual(name && { name });
  });

  it.each(["signInWithGoogle", "signInWithApple"] as const)(
    "gives nothing if they change their mind, and fails otherwise: %s",
    async (signIn) => {
      const ask = onAPhone()[signIn]!;

      SocialLogin.login.mockRejectedValueOnce(
        new Error("The user canceled the sign-in flow."),
      );
      expect(await ask()).toBeNull();

      SocialLogin.login.mockRejectedValueOnce(new Error("No such client"));
      await expect(ask()).rejects.toThrow("No such client");

      SocialLogin.login.mockResolvedValueOnce({ result: {} });
      await expect(ask()).rejects.toThrow("gave no code");
    },
  );
});
