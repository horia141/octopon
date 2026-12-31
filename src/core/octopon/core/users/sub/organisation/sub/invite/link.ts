import type { InviteExternalId } from "@octopon/webapi-client";
import { z } from "zod";

/** The id that the link of an invite has. */
export const InviteIdSchema = z.string().uuid();

/** The page that an invite is used on, which is what its link opens. */
export function invitePath(inviteId: InviteExternalId): string {
  return `/app/lifecycle/invite/${inviteId}`;
}

/**
 * The address of a page on the way to using an invite, such as the one to sign
 * in, which goes on with the invite afterwards. Without one it is just the page.
 */
export function withInvite(
  path: string,
  inviteId: InviteExternalId | null,
): string {
  return inviteId === null ? path : `${path}?invite=${inviteId}`;
}

/** The invite that somebody at this address is on the way to use, if any. */
export function inviteOnTheWay(url: string): InviteExternalId | null {
  const parsed = InviteIdSchema.safeParse(
    new URL(url).searchParams.get("invite"),
  );
  return parsed.success ? parsed.data : null;
}

/** Where to go once done on the way: to the invite, or to the app without one. */
export function afterTheWay(inviteId: InviteExternalId | null): string {
  return inviteId === null ? "/app" : invitePath(inviteId);
}
