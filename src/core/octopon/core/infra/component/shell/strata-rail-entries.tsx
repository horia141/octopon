import KeyboardDoubleArrowLeftIcon from "@mui/icons-material/KeyboardDoubleArrowLeft";
import KeyboardDoubleArrowRightIcon from "@mui/icons-material/KeyboardDoubleArrowRight";
import { Box } from "@mui/material";
import { useContext } from "react";
import { useLocation } from "react-router";

import type { RailEntry } from "#/core/infra/component/shell/rail-entry";
import { RailItem } from "#/core/infra/component/shell/rail-item";
import { ShellMenuContext } from "#/core/infra/component/shell/shell-menu-context";
import { StrataAccountMenu } from "#/core/infra/component/shell/strata-account-menu";
import { StrataOrganisationMenu } from "#/core/infra/component/shell/strata-organisation-menu";

interface StrataRailEntriesProps {
  /** Show labels beside the icons, in a wider rail. */
  expanded: boolean;
  /** Whether there is room for the wider rail, so the toggle is offered. */
  canExpand: boolean;
  onToggleExpanded: () => void;
  /** Called after the user picks a destination, e.g. to close a drawer. */
  onNavigate?: () => void;
}

/**
 * The rail's items: the organisation and its places at the top, and at the
 * bottom the width toggle, the places of their own and the account. Used in the
 * rail on big screens and in the drawer on small ones.
 */
export function StrataRailEntries(props: StrataRailEntriesProps) {
  const { pathname } = useLocation();
  const menu = useContext(ShellMenuContext);

  const item = (entry: RailEntry) => (
    <RailItem
      key={entry.to}
      label={entry.label}
      icon={entry.icon}
      to={entry.to}
      expanded={props.expanded}
      active={pathname === entry.to || pathname.startsWith(`${entry.to}/`)}
      onClick={props.onNavigate}
    />
  );

  return (
    <>
      <StrataOrganisationMenu
        expanded={props.expanded}
        onNavigate={props.onNavigate}
      />
      {menu.entries.map(item)}
      <Box sx={{ flex: 1 }} />
      {props.canExpand && (
        <RailItem
          label={props.expanded ? "Collapse menu" : "Expand menu"}
          icon={
            props.expanded
              ? KeyboardDoubleArrowLeftIcon
              : KeyboardDoubleArrowRightIcon
          }
          expanded={props.expanded}
          onClick={props.onToggleExpanded}
        />
      )}
      {menu.ownEntries.map(item)}
      <StrataAccountMenu expanded={props.expanded} />
    </>
  );
}
