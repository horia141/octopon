import { OrganisationRole } from "@octopon/webapi-client";

/** What people see a role as. */
export function organisationRoleName(role: OrganisationRole): string {
  switch (role) {
    case OrganisationRole.OWNER:
      return "Owner";
    case OrganisationRole.MEMBER:
      return "Member";
  }
}
