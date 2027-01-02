import { QuickEditStatus } from "@octopon/webapi-client";

/** What people call it. */
export function quickEditStatusName(status: QuickEditStatus): string {
  switch (status) {
    case QuickEditStatus.WAITING:
      return "Waiting to start";
    case QuickEditStatus.WORKING:
      return "Working";
    case QuickEditStatus.ASKING:
      return "Has a question";
    case QuickEditStatus.READY:
      return "Ready";
    case QuickEditStatus.STOPPED:
    case QuickEditStatus.AT_LIMIT:
      return "Paused";
    case QuickEditStatus.FAILED:
      return "Failed";
    case QuickEditStatus.ACCEPTED:
      return "Accepted";
    case QuickEditStatus.DISCARDED:
      return "Discarded";
  }
}

/** Whether somebody decided about it, after which it can only be read. */
export function isQuickEditOver(status: QuickEditStatus): boolean {
  return (
    status === QuickEditStatus.ACCEPTED || status === QuickEditStatus.DISCARDED
  );
}

/** Whether the agent has something to do, and did not say yet what came out. */
export function isAgentAtIt(status: QuickEditStatus): boolean {
  return (
    status === QuickEditStatus.WAITING ||
    status === QuickEditStatus.WORKING ||
    status === QuickEditStatus.ASKING
  );
}
