import type {
  Organisation,
  OrganisationRole,
  User,
} from "@octopon/webapi-client";
import { UserRole } from "@octopon/webapi-client";
import { createContext } from "react";

/** An organisation that who is signed in is in, and their role there. */
export interface OwnOrganisation extends Pick<Organisation, "ref_id" | "name"> {
  role: OrganisationRole;
}

/** What every page needs to know when somebody is signed in. */
export interface TopLevelInfo {
  user: Pick<User, "ref_id" | "name" | "email_address" | "timezone" | "role">;
  /** All that they are in, by name. */
  organisations: readonly OwnOrganisation[];
  /** The one that the menu is of: the one the page is in, or the last one. */
  organisation: OwnOrganisation | null;
}

export const TopLevelInfoContext = createContext<TopLevelInfo>({
  user: {
    ref_id: "",
    name: "",
    email_address: "",
    timezone: "UTC",
    role: UserRole.STANDARD,
  },
  organisations: [],
  organisation: null,
});
