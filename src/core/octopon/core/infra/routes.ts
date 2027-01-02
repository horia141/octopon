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
export function organisationGeneral(refId: string): string {
  return `${organisationAbout(refId)}/general`;
}

/** Who is in an organisation, and who is invited. */
export function organisationMembers(refId: string): string {
  return `${organisationAbout(refId)}/members`;
}

/** An app, with the places in it. */
export function appPath(organisationId: string, refId: string): string {
  return `${organisationHome(organisationId)}/${refId}`;
}

/** What is in a folder of an app. The top one is the empty path. */
export function appFolder(
  organisationId: string,
  refId: string,
  folder: string,
): string {
  const files = `${appPath(organisationId, refId)}/files`;
  return folder === "" ? files : `${files}/folder/${inAddress(folder)}`;
}

/** A file of an app, beside the folder that it is in. */
export function appFile(
  organisationId: string,
  refId: string,
  file: string,
): string {
  return `${appPath(organisationId, refId)}/files/file/${inAddress(file)}`;
}

/** The changes to an app, or one of them beside the others. */
export function appHistory(
  organisationId: string,
  refId: string,
  changeId?: string,
): string {
  const history = `${appPath(organisationId, refId)}/history`;
  return changeId === undefined ? history : `${history}/${changeId}`;
}

/** The quick edits of an app, or one of them beside the others. */
export function appQuickEdits(
  organisationId: string,
  refId: string,
  quickEditId?: string,
): string {
  const quickEdits = `${appPath(organisationId, refId)}/quick-edits`;
  return quickEditId === undefined
    ? quickEdits
    : `${quickEdits}/${quickEditId}`;
}

/** A path in an app can have anything in it, such as a `#` or a `?`. */
function inAddress(path: string): string {
  return path.split("/").map(encodeURIComponent).join("/");
}

/** The folder of an app that an address shows, also when it shows a file in there. */
export function extractFolderFromPath(path: string): string {
  const folder = shownAt(path, "folder");
  return folder ?? folderOf(extractFileFromPath(path));
}

/**
 * The file of an app that an address shows. What the router makes of the
 * address is not it, as there a `%2F` in a name is a `/` too.
 */
export function extractFileFromPath(path: string): string {
  return shownAt(path, "file") ?? "";
}

function shownAt(path: string, what: "folder" | "file"): string | undefined {
  // From the start, as what is in an app can have folders called the same.
  return new RegExp(`^(?:/[^/]+){5}/files/${what}/(.+)$`)
    .exec(path)?.[1]
    .split("/")
    .map(decodeURIComponent)
    .join("/");
}

/** The folder that a file or folder is in. */
export function folderOf(path: string): string {
  return path.split("/").slice(0, -1).join("/");
}
