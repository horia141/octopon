import {
  Box,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  TextField,
} from "@mui/material";
import type { PropsWithChildren, ReactNode, RefObject } from "react";
import { useEffect, useRef, useState } from "react";

import {
  strataColors,
  strataRadius,
} from "#/core/infra/component/strata-tokens";

interface ConfirmDialogProps {
  open: boolean;
  onClose: () => void;
  title: string;
  /** What the button that goes on with it says. */
  confirm: string;
  /** What that button posts as the intent of the form that the dialog is in. */
  intent: string;
  /**
   * What has to be typed before it goes on, such as the name of what is lost.
   * For what nobody should do by mistake.
   */
  typeFirst?: string;
}

/**
 * Asks before something that cannot be undone. It goes inside of the form that
 * does it, and its children say what will happen. `y` goes on with it and `n`
 * does not, unless there is something to type.
 */
export function ConfirmDialog(props: PropsWithChildren<ConfirmDialogProps>) {
  return (
    // Inside of the form, and not at the end of the page, or its button would
    // submit nothing.
    <Dialog
      open={props.open}
      onClose={props.onClose}
      disablePortal
      slotProps={{
        // The footer then says which keys there are.
        root:
          props.typeFirst === undefined
            ? ({ "data-strata-confirm": "" } as object)
            : {},
      }}
    >
      <DialogTitle>{props.title}</DialogTitle>
      {/* Of its own, so that it starts anew each time that it opens. */}
      <Question {...props} />
    </Dialog>
  );
}

function Question(props: PropsWithChildren<ConfirmDialogProps>) {
  const { typeFirst } = props;
  const [typed, setTyped] = useState("");
  const confirmRef = useRef<HTMLButtonElement>(null);
  const boxRef = useRef<HTMLInputElement>(null);
  useEffect(() => boxRef.current?.focus(), []);
  const hasKeys = typeFirst === undefined;
  useConfirmKeys(props.open && hasKeys, confirmRef, props.onClose);

  return (
    <>
      <DialogContent>
        {props.children}
        {typeFirst !== undefined && (
          <TextField
            label={`Type “${typeFirst}” to go on`}
            value={typed}
            onChange={(event) => setTyped(event.target.value)}
            autoComplete="off"
            inputRef={boxRef}
            fullWidth
            sx={{ marginTop: "1rem" }}
          />
        )}
      </DialogContent>
      <DialogActions>
        <Button
          onClick={props.onClose}
          aria-keyshortcuts={hasKeys ? "n" : undefined}
        >
          {hasKeys ? <WithKey keyName="n">Cancel</WithKey> : "Cancel"}
        </Button>
        <Button
          ref={confirmRef}
          variant="contained"
          color="warning"
          type="submit"
          name="intent"
          value={props.intent}
          disabled={typeFirst !== undefined && typed.trim() !== typeFirst}
          onClick={props.onClose}
          aria-keyshortcuts={hasKeys ? "y" : undefined}
        >
          {hasKeys ? (
            <WithKey keyName="y">{props.confirm}</WithKey>
          ) : (
            props.confirm
          )}
        </Button>
      </DialogActions>
    </>
  );
}

/**
 * `y` answers yes and `n` no, wherever the focus is in the dialog. Not with
 * `Ctrl`, `Alt` or `Cmd` held, so that the shortcuts of the browser still work.
 */
function useConfirmKeys(
  on: boolean,
  confirmRef: RefObject<HTMLButtonElement | null>,
  onNo: () => void,
) {
  useEffect(() => {
    if (!on) {
      return;
    }
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.ctrlKey || event.altKey || event.metaKey || event.repeat) {
        return;
      }
      const key = event.key.toLowerCase();
      if (key !== "y" && key !== "n") {
        return;
      }
      event.preventDefault();
      event.stopPropagation();
      if (key === "n") {
        onNo();
      } else {
        confirmRef.current?.click();
      }
    };
    window.addEventListener("keydown", onKeyDown, true);
    return () => window.removeEventListener("keydown", onKeyDown, true);
  }, [on, confirmRef, onNo]);
}

/** What a button says, with the key that presses it, drawn as the footer does. */
function WithKey(props: { keyName: string; children: ReactNode }) {
  return (
    <>
      {props.children}
      <Box
        component="kbd"
        aria-hidden
        sx={{
          marginLeft: "8px",
          fontFamily: "inherit",
          fontSize: "0.75em",
          lineHeight: "14px",
          paddingInline: "5px",
          textTransform: "none",
          color: "inherit",
          border: `1px solid ${strataColors.lineStrong}`,
          borderRadius: `${strataRadius.small}px`,
        }}
      >
        {props.keyName}
      </Box>
    </>
  );
}
