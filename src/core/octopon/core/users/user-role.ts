import { UserRole } from "@octopon/webapi-client";

/** What people see the role of a user on the instance as. */
export function userRoleName(role: UserRole): string {
  switch (role) {
    case UserRole.ADMIN:
      return "Admin";
    case UserRole.STANDARD:
      return "Standard";
  }
}
