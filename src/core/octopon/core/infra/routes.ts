import { z } from "zod";

/**
 * The id of something in an address. Anything else there is the address of
 * nothing, which the server has no answer for.
 */
export const RefIdSchema = z.string().regex(/^\d{1,9}$/);

/** Where somebody looks after their own account. */
export const ACCOUNT_PATH = "/app/account";

/** Where they change their password, or add one. */
export const PASSWORD_PATH = "/app/account/password";

/** Where they see one of their devices, and can rename it. */
export function devicePath(refId: string): string {
  return `/app/account/devices/${refId}`;
}

/** What a page that stays open tells that its device is still used. */
export const DEVICE_SEEN_PATH = "/app/devices/seen";

/** What a page tells where its device gets notifications. */
export const DEVICE_NOTIFICATIONS_PATH = "/app/devices/notifications";

/** Where the admins of the instance look after its users. */
export const ADMIN_PATH = "/app/admin";

/** Whether a page is of the app, for who is signed in or wants to be. */
export function isAppPath(path: string): boolean {
  return /^\/app(?:\/|$)/.test(path);
}

/** Whether a page is only for who is signed in, unlike those for getting there. */
export function isSignedInPath(path: string): boolean {
  return /^\/app(?!\/lifecycle(?:\/|$))(?:\/|$)/.test(path);
}

// What the addresses of the pages of who is signed in are made of. They start
// with `/app`, and those of an organisation with `/app/organisations/12`.
const PLACE = /^(\/app(?:\/organisations\/[^/]+)?\/[^/]+)(?:\/[^/]+)?/;

/** The address of the list an address is in: `…/apps` for `…/apps/7/settings`. */
export function extractTrunkFromPath(path: string): string {
  return PLACE.exec(path)?.[1] ?? path;
}

/** The address of the item an address is in: `…/apps/7` for `…/apps/7/settings`. */
export function extractBranchFromPath(path: string): string {
  return PLACE.exec(path)?.[0] ?? path;
}

/** The id of the organisation that an address is in, or null if it is in none. */
export function extractOrganisationFromPath(path: string): string | null {
  const id = /^\/app\/organisations\/([^/]+)/.exec(path)?.[1] ?? null;
  return id === "new" ? null : id;
}

/** Where somebody gets when they go to an organisation: its apps. */
export function organisationHome(refId: string): string {
  return `/app/organisations/${refId}/apps`;
}

/** The places about the organisation itself. */
export function organisationAbout(refId: string): string {
  return `/app/organisations/${refId}/about`;
}

/** What an organisation says about itself, such as its name. */
export function organisationProperties(refId: string): string {
  return `${organisationAbout(refId)}/properties`;
}

/** Who is in an organisation, and who is invited. */
export function organisationMembers(refId: string): string {
  return `${organisationAbout(refId)}/members`;
}
