import type { SvgIcon } from "@mui/material";

/** A place the menu on the left leads to. */
export interface RailEntry {
  label: string;
  to: string;
  icon: typeof SvgIcon;
}
