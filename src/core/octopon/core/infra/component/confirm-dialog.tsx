import {
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
} from "@mui/material";
import type { PropsWithChildren } from "react";

interface ConfirmDialogProps {
  open: boolean;
  onClose: () => void;
  title: string;
  /** What the button that goes on with it says. */
  confirm: string;
  /** What that button posts as the intent of the form that the dialog is in. */
  intent: string;
}

/**
 * Asks before something that cannot be undone. It goes inside of the form that
 * does it, and its children say what will happen.
 */
export function ConfirmDialog(props: PropsWithChildren<ConfirmDialogProps>) {
  return (
    // Inside of the form, and not at the end of the page, or its button would
    // submit nothing.
    <Dialog open={props.open} onClose={props.onClose} disablePortal>
      <DialogTitle>{props.title}</DialogTitle>
      <DialogContent>{props.children}</DialogContent>
      <DialogActions>
        <Button onClick={props.onClose}>Cancel</Button>
        <Button
          variant="contained"
          color="warning"
          type="submit"
          name="intent"
          value={props.intent}
          onClick={props.onClose}
        >
          {props.confirm}
        </Button>
      </DialogActions>
    </Dialog>
  );
}
