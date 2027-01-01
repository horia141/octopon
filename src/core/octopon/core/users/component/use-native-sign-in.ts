import { useState } from "react";
import { useSubmit } from "react-router";

/** What the phone gives of somebody who said yes: something for the server to exchange. */
export interface NativeSignInCode {
  code: string;
  /** Their name, which only Apple says, and only the first time. */
  userJson: string | null;
}

/** Asks somebody through the phone. They can change their mind, and there is null then. */
type AskThroughPhone = () => Promise<NativeSignInCode | null>;

/** What the phone asks somebody with, in the mobile app. */
export interface NativeSignInHandlers {
  signInWithGoogle: AskThroughPhone;
  /** Android has nothing for it. */
  signInWithApple: AskThroughPhone | null;
}

/** Asks somebody through the phone, and posts what it gave to one of our pages. */
export function useNativeSignIn() {
  const submit = useSubmit();
  const [isAsking, setIsAsking] = useState(false);
  const [hasFailed, setHasFailed] = useState(false);

  async function signIn(ask: AskThroughPhone, action: string): Promise<void> {
    setHasFailed(false);
    setIsAsking(true);
    try {
      const signedIn = await ask();
      if (signedIn !== null) {
        const { code, userJson } = signedIn;
        await submit(userJson === null ? { code } : { code, user: userJson }, {
          method: "post",
          action,
        });
      }
    } catch (error) {
      // What the phone says is for us, such as that a client id is wrong.
      console.error("Asking through the phone failed", error);
      setHasFailed(true);
    }
    setIsAsking(false);
  }

  return { isAsking, hasFailed, signIn };
}
