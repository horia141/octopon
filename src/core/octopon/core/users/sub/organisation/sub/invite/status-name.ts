import { InviteStatus } from "@octopon/webapi-client";

/** What people see the status of an invite as. */
export function inviteStatusName(status: InviteStatus): string {
  switch (status) {
    case InviteStatus.PENDING:
      return "Pending";
    case InviteStatus.USED:
      return "Used";
    case InviteStatus.EXPIRED:
      return "Expired";
    case InviteStatus.REVOKED:
      return "Revoked";
  }
}
