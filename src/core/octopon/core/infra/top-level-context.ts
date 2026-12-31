import type { User } from "@octopon/webapi-client";
import { createContext } from "react";

/** What every page needs to know when somebody is signed in. */
export interface TopLevelInfo {
  user: Pick<User, "name" | "email_address">;
}

export const TopLevelInfoContext = createContext<TopLevelInfo>({
  user: { name: "", email_address: "" },
});
