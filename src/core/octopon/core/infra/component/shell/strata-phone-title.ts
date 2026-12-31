import type { StrataCrumb } from "#/core/infra/strata/strata-crumb";

export interface StrataPhoneTitle {
  /** The line above the title: where it is under, in mono. */
  trail: string;
  title: string;
}

/**
 * What the phone's top bar says for the path: the label of the last
 * part, with the one before it above, so `Apps` over `Groceries`. The routes
 * supply the labels. The first has the name of the product above it.
 */
export function strataPhoneTitle(
  crumbs: readonly StrataCrumb[],
  publicName: string,
): StrataPhoneTitle {
  const last = crumbs[crumbs.length - 1];
  if (last === undefined) {
    return { trail: "", title: publicName };
  }
  const before = crumbs[crumbs.length - 2];
  return {
    trail: before === undefined ? `${publicName} /` : `${before.label} /`,
    title: last.label,
  };
}
