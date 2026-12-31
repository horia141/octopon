import AccountCircleOutlinedIcon from "@mui/icons-material/AccountCircleOutlined";
import LogoutIcon from "@mui/icons-material/Logout";
import {
  Box,
  Divider,
  ListItemIcon,
  ListItemText,
  Menu,
  MenuItem,
  Typography,
} from "@mui/material";
import { useContext, useId, useState } from "react";
import { Form, Link, useLocation } from "react-router";

import { RailItem } from "#/core/infra/component/shell/rail-item";
import { ShellMenuContext } from "#/core/infra/component/shell/shell-menu-context";
import { TopLevelInfoContext } from "#/core/infra/top-level-context";

interface StrataAccountMenuProps {
  /** Show the label beside the icon, in a wider rail. */
  expanded: boolean;
  /** Called after the user picks a place, e.g. to close a drawer. */
  onNavigate?: () => void;
}

/**
 * The last item of the rail: who is signed in, the places of their own, and how
 * to sign out.
 */
export function StrataAccountMenu(props: StrataAccountMenuProps) {
  const { user } = useContext(TopLevelInfoContext);
  const { ownEntries } = useContext(ShellMenuContext);
  const { pathname } = useLocation();
  const [anchor, setAnchor] = useState<HTMLElement | null>(null);
  // The rail and the drawer can both be on the page, each with a form.
  const formId = useId();

  return (
    <>
      <RailItem
        label="Account"
        icon={AccountCircleOutlinedIcon}
        expanded={props.expanded}
        active={ownEntries.some(
          ({ to }) => pathname === to || pathname.startsWith(`${to}/`),
        )}
        onClick={(event) => setAnchor(event.currentTarget)}
        ariaProps={{
          "aria-haspopup": "menu",
          "aria-expanded": anchor !== null,
        }}
      />
      {/* The whole document is loaded again, so nothing of theirs stays. */}
      <Form
        id={formId}
        method="post"
        action="/app/lifecycle/logout"
        reloadDocument
      />
      <Menu
        anchorEl={anchor}
        open={anchor !== null}
        onClose={() => setAnchor(null)}
        anchorOrigin={{ vertical: "top", horizontal: "right" }}
        transformOrigin={{ vertical: "bottom", horizontal: "left" }}
      >
        <Box component="li" role="presentation" sx={{ px: 2, py: 1 }}>
          <Typography noWrap>{user.name}</Typography>
          <Typography variant="body2" color="textSecondary" noWrap>
            {user.email_address}
          </Typography>
        </Box>
        <Divider component="li" />
        {ownEntries.map(({ label, to, icon: Icon }) => (
          <MenuItem
            key={to}
            component={Link}
            to={to}
            onClick={() => {
              setAnchor(null);
              props.onNavigate?.();
            }}
          >
            <ListItemIcon>
              <Icon fontSize="small" />
            </ListItemIcon>
            <ListItemText>{label}</ListItemText>
          </MenuItem>
        ))}
        <MenuItem component="button" type="submit" form={formId}>
          <ListItemIcon>
            <LogoutIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText>Sign out</ListItemText>
        </MenuItem>
      </Menu>
    </>
  );
}
