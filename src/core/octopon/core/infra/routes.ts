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
