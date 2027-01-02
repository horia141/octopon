import { Box, Button, OutlinedInput, Stack } from "@mui/material";
import { type QuickEditSummary, QuickEditStatus } from "@octopon/webapi-client";
import { type KeyboardEvent, useRef, useState } from "react";
import type { FetcherWithComponents } from "react-router";

import { isAgentAtIt } from "#/core/builder/sub/quick_edit/status";
import { usdOf } from "#/core/common/money";
import type { ActionResult } from "#/core/infra/action-result";
import { ConfirmDialog } from "#/core/infra/component/confirm-dialog";
import { FieldError, GlobalError } from "#/core/infra/component/errors";

interface ComposerProps {
  quickEdit: QuickEditSummary;
  /** How much more it can cost if it goes on at its limit. */
  moreCostUsd: number;
  /** The address of the quick edit, whose action takes what is said and done. */
  address: string;
  /** What posts it. */
  fetcher: FetcherWithComponents<ActionResult<unknown>>;
  /** What the agent asked, while it waits for that. */
  questionId: string | undefined;
}

/** What to say at the end of a conversation, and what else can be done about the quick edit. */
export function Composer(props: ComposerProps) {
  const { quickEdit, fetcher } = props;
  const { status } = quickEdit;
  const send = useRef<HTMLButtonElement>(null);
  const [text, setText] = useState("");
  const [asksToDiscard, setAsksToDiscard] = useState(false);
  const inputsEnabled = fetcher.state === "idle";
  const result = fetcher.data;
  const isAtIt = isAgentAtIt(status);

  // What was said is in the conversation now.
  const [lastResult, setLastResult] = useState(result);
  if (result !== lastResult) {
    setLastResult(result);
    if (result?.theType === "no-error-no-data") {
      setText("");
    }
  }

  /** As in other places where one says something: with the button, or without the mouse. */
  function sendWithKeys(event: KeyboardEvent) {
    if (event.key === "Enter" && (event.metaKey || event.ctrlKey)) {
      event.preventDefault();
      send.current?.click();
    }
  }

  return (
    <fetcher.Form method="post" action={props.address}>
      <Stack spacing={1}>
        <GlobalError actionResult={result} />
        {status !== QuickEditStatus.WAITING && (
          <div>
            <OutlinedInput
              name="text"
              multiline
              fullWidth
              minRows={2}
              maxRows={12}
              value={text}
              onChange={(event) => setText(event.target.value)}
              onKeyDown={sendWithKeys}
              placeholder={promptOf(status)}
              disabled={!inputsEnabled}
              // As long as the server takes.
              slotProps={{
                input: { "aria-label": promptOf(status), maxLength: 10000 },
              }}
            />
            <FieldError actionResult={result} fieldName="/text" />
          </div>
        )}
        {props.questionId !== undefined && (
          <input type="hidden" name="questionId" value={props.questionId} />
        )}

        <Box sx={{ display: "flex", flexWrap: "wrap", gap: 1 }}>
          {!isAtIt && quickEdit.has_changes && (
            <Button
              type="submit"
              name="intent"
              value="accept"
              variant="contained"
              disabled={!inputsEnabled}
            >
              Accept
            </Button>
          )}
          {status === QuickEditStatus.AT_LIMIT ? (
            <Button
              ref={send}
              type="submit"
              name="intent"
              value="go-on"
              variant="outlined"
              disabled={!inputsEnabled}
            >
              Go on, for up to {usdOf(props.moreCostUsd)} more
            </Button>
          ) : (
            status !== QuickEditStatus.WAITING && (
              <Button
                ref={send}
                type="submit"
                name="intent"
                value={props.questionId === undefined ? "say" : "answer"}
                variant="outlined"
                disabled={!inputsEnabled || text.trim() === ""}
              >
                {props.questionId === undefined ? "Send" : "Answer"}
              </Button>
            )
          )}
          {status === QuickEditStatus.FAILED && (
            <Button
              type="submit"
              name="intent"
              value="try-again"
              variant="outlined"
              disabled={!inputsEnabled}
            >
              Try again
            </Button>
          )}
          {isAtIt ? (
            <Button
              type="submit"
              name="intent"
              value="stop"
              variant="outlined"
              disabled={!inputsEnabled}
            >
              Stop
            </Button>
          ) : (
            <Button
              disabled={!inputsEnabled}
              onClick={() => setAsksToDiscard(true)}
            >
              Discard…
            </Button>
          )}
        </Box>
      </Stack>

      <ConfirmDialog
        open={asksToDiscard}
        onClose={() => setAsksToDiscard(false)}
        title="Discard this quick edit?"
        confirm="Discard"
        intent="discard"
      >
        What it changed is then gone, and the app stays as it is. The
        conversation stays.
      </ConfirmDialog>
    </fetcher.Form>
  );
}

/** What the field is for. */
function promptOf(status: QuickEditStatus): string {
  switch (status) {
    case QuickEditStatus.WORKING:
      return "Say something while it works";
    case QuickEditStatus.ASKING:
      return "Answer something else";
    case QuickEditStatus.READY:
      return "What else should change?";
    default:
      return "How should it go on?";
  }
}
