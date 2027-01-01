// Signing in with Google and Apple through the phone, in the mobile app. It signs nobody in by
// itself: it gives a code, which the server exchanges as it does that of a browser.
import { FrontDoorInfoContext } from "@octopon/core/infra/frontdoor-info-context";
import { hasShellFeature, ShellFeature } from "@octopon/core/shell-feature";
import type {
  NativeSignInCode,
  NativeSignInHandlers,
} from "@octopon/core/users/component/use-native-sign-in";
import { AppPlatform, AppShell } from "@octopon/webapi-client";
import { useContext, useMemo } from "react";

import type { NativeSignInConfig } from "~/logic/config";
import { ServicePropertiesContext } from "~/logic/config";

/**
 * How somebody signs in with Google and Apple from here. Their pages leave the mobile app, for a
 * browser that cannot come back to it. So one that can't ask through the phone has neither.
 */
export function useOauthProviderButtonProps(): {
  disabled: boolean;
  nativeSignIn?: NativeSignInHandlers;
} {
  const frontDoor = useContext(FrontDoorInfoContext);
  const { nativeSignIn: config } = useContext(ServicePropertiesContext);
  const { appShell, appPlatform } = frontDoor;
  const isNative = hasShellFeature(frontDoor, ShellFeature.NATIVE_SIGN_IN);

  const nativeSignIn = useMemo(
    () =>
      isNative
        ? {
            signInWithGoogle: () => signInWithGoogleNatively(config),
            // What the phone is comes from the front door, and not from Capacitor, so that the
            // server draws the same.
            signInWithApple: [
              AppPlatform.MOBILE_IOS,
              AppPlatform.TABLET_IOS,
            ].includes(appPlatform)
              ? signInWithAppleNatively
              : null,
          }
        : undefined,
    [isNative, config, appPlatform],
  );

  return {
    disabled: appShell === AppShell.MOBILE_CAPACITOR && !isNative,
    nativeSignIn,
  };
}

async function signInWithGoogleNatively(
  config: NativeSignInConfig,
): Promise<NativeSignInCode | null> {
  const { SocialLogin } = await import("@capgo/capacitor-social-login");
  await SocialLogin.initialize({
    google: {
      webClientId: config.googleWebClientId,
      iOSClientId: config.googleIosClientId,
      // The code is for the server, which is the client of the web.
      iOSServerClientId: config.googleWebClientId,
      // It gives a code then, and not what the code is exchanged for.
      mode: "offline",
    },
  });

  return await unlessCancelled(async () => {
    const { result } = await SocialLogin.login({
      provider: "google",
      // Asks them each time, as the page of Google does. Without that there may be no refresh
      // token for the code, and nobody signs up without one.
      options: { forceRefreshToken: true },
    });
    if (!("serverAuthCode" in result)) {
      throw new Error("Google gave no code");
    }
    return { code: result.serverAuthCode, userJson: null };
  });
}

async function signInWithAppleNatively(): Promise<NativeSignInCode | null> {
  const { SocialLogin } = await import("@capgo/capacitor-social-login");
  await SocialLogin.initialize({
    apple: {
      // Without one, the plugin does not go to a server itself.
      redirectUrl: "",
      // It gives the code as it is then.
      useProperTokenExchange: true,
    },
  });

  return await unlessCancelled(async () => {
    const { result } = await SocialLogin.login({
      provider: "apple",
      options: { scopes: ["name", "email"] },
    });
    if (!result.authorizationCode) {
      throw new Error("Apple gave no code");
    }
    const { givenName, familyName } = result.profile;
    return {
      code: result.authorizationCode,
      // As Apple says it to a browser.
      userJson:
        givenName || familyName
          ? JSON.stringify({
              name: { firstName: givenName ?? "", lastName: familyName ?? "" },
            })
          : null,
    };
  });
}

async function unlessCancelled(
  login: () => Promise<NativeSignInCode>,
): Promise<NativeSignInCode | null> {
  try {
    return await login();
  } catch (error) {
    // Apple's own number for it is 1001, and Google's on Android is 12501.
    if (/cancel|dismiss|1001|12501/i.test(String(error))) {
      return null;
    }
    throw error;
  }
}
