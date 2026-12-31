import type { RefObject } from "react";
import { useNavigate } from "react-router";

import type { StrataCommand } from "#/core/infra/component/layout/strata-command";
import {
  strataCommandsOfActions,
  type StrataActionsHost,
} from "#/core/infra/component/layout/strata-commands-of-actions";
import { strataSubmitIntent } from "#/core/infra/component/layout/strata-submit-intent";
import { useStrataCommands } from "#/core/infra/component/layout/use-strata-commands";
import type { ActionDesc } from "#/core/infra/component/section-actions";
import { useSectionFiltersPreserver } from "#/core/infra/component/use-section-filter";

/**
 * What running the actions of a section needs of the page they are on: where
 * to go, and which form to submit (the one `element` is in).
 */
export function useStrataActionsHost(
  element: RefObject<HTMLElement | null>,
  inputsEnabled: boolean,
): StrataActionsHost {
  const navigate = useNavigate();
  const preserveFilters = useSectionFiltersPreserver();
  return {
    inputsEnabled,
    go: (link) => navigate(preserveFilters(link)),
    submit: (intent, form) => strataSubmitIntent(element.current, intent, form),
  };
}

/**
 * Offers the actions of a section to the menu of commands, from the same
 * descriptions it draws its buttons from, so every section's actions are in
 * it without the section saying so. Gives the commands back for the one that
 * draws them (the footer wants to know whether there are any).
 */
export function useStrataActionCommands(
  element: RefObject<HTMLElement | null>,
  actions: readonly ActionDesc[],
  inputsEnabled: boolean,
): StrataCommand[] {
  const host = useStrataActionsHost(element, inputsEnabled);
  const commands = strataCommandsOfActions(actions, host);
  useStrataCommands(
    () => element.current,
    () => commands,
  );
  return commands;
}
