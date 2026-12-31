import AddIcon from "@mui/icons-material/Add";
import BusinessIcon from "@mui/icons-material/BusinessOutlined";
import ListIcon from "@mui/icons-material/ListOutlined";
import {
  Divider,
  ListItemIcon,
  ListItemText,
  Menu,
  MenuItem,
} from "@mui/material";
import { useContext, useState } from "react";
import { Link } from "react-router";

import { RailItem } from "#/core/infra/component/shell/rail-item";
import { organisationHome } from "#/core/infra/routes";
import { TopLevelInfoContext } from "#/core/infra/top-level-context";

interface StrataOrganisationMenuProps {
  /** Show the name beside the icon, in a wider rail. */
  expanded: boolean;
  /** Called after the user picks a destination, e.g. to close a drawer. */
  onNavigate?: () => void;
}

/**
 * The first item of the rail: the organisation that the places under it are of,
 * and the way to another. There is none for somebody who is in no organisation.
 */
export function StrataOrganisationMenu(props: StrataOrganisationMenuProps) {
  const { organisation, organisations } = useContext(TopLevelInfoContext);
  const [anchor, setAnchor] = useState<HTMLElement | null>(null);

  if (organisation === null) {
    return null;
  }

  const go = () => {
    setAnchor(null);
    props.onNavigate?.();
  };

  return (
    <>
      <RailItem
        label={organisation.name}
        icon={BusinessIcon}
        expanded={props.expanded}
        onClick={(event) => setAnchor(event.currentTarget)}
        ariaProps={{
          "aria-haspopup": "menu",
          "aria-expanded": anchor !== null,
        }}
      />
      <Menu
        anchorEl={anchor}
        open={anchor !== null}
        onClose={() => setAnchor(null)}
        anchorOrigin={{ vertical: "top", horizontal: "right" }}
        slotProps={{
          paper: { sx: { maxWidth: "20rem" } },
          list: { "aria-label": "Organisations" },
        }}
      >
        {organisations.map((it) => (
          <MenuItem
            key={it.ref_id}
            component={Link}
            to={organisationHome(it.ref_id)}
            selected={it.ref_id === organisation.ref_id}
            aria-current={it.ref_id === organisation.ref_id || undefined}
            onClick={go}
          >
            <ListItemText slotProps={{ primary: { noWrap: true } }}>
              {it.name}
            </ListItemText>
          </MenuItem>
        ))}
        <Divider component="li" />
        <MenuItem component={Link} to="/app/organisations" onClick={go}>
          <ListItemIcon>
            <ListIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText>All organisations</ListItemText>
        </MenuItem>
        <MenuItem component={Link} to="/app/organisations/new" onClick={go}>
          <ListItemIcon>
            <AddIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText>New organisation</ListItemText>
        </MenuItem>
      </Menu>
    </>
  );
}
