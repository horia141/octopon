import { UserAuthMethod } from "@octopon/webapi-client";

/** What people see a way to sign in as. */
export function authMethodName(method: UserAuthMethod): string {
  switch (method) {
    case UserAuthMethod.LOCAL:
      return "Email and password";
    case UserAuthMethod.GOOGLE:
      return "Google";
    case UserAuthMethod.APPLE:
      return "Apple";
  }
}
