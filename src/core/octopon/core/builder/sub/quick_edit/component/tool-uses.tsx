import { Alert, Box, Button } from "@mui/material";
import type { LoadQuickEditOutputResult } from "@octopon/webapi-client";
import { useFetcher } from "react-router";

import type { ToolUse } from "#/core/builder/sub/quick_edit/conversation";
import type { SomeErrorNoData } from "#/core/infra/action-result";
import { strataColors, strataType } from "#/core/infra/component/strata-tokens";

// More than this in a row fold into one line.
const MANY = 3;

interface ToolUsesProps {
  /** What the agent did in a row, without saying anything in between. */
  toolUses: readonly ToolUse[];
  /** The address of the quick edit, for long outputs. */
  address: string;
}

/** What the agent did, such as reading a file, with one line for each. */
export function ToolUses({ toolUses, address }: ToolUsesProps) {
  const lines = toolUses.map((toolUse) => (
    // It gets another event once it is done, and is still the same one.
    <ToolUseLine
      key={toolUse.tool_use_id}
      toolUse={toolUse}
      address={address}
    />
  ));
  if (toolUses.length <= MANY) {
    return <Lines>{lines}</Lines>;
  }

  const last = toolUses.at(-1) as ToolUse;
  return (
    <Lines>
      <details>
        <summary>
          {toolUses.length} steps
          {last.isGoingOn && (
            <>
              , now: <WhatItDid toolUse={last} />
            </>
          )}
        </summary>
        <Box sx={{ paddingLeft: 2 }}>{lines}</Box>
      </details>
    </Lines>
  );
}

function Lines(props: { children: React.ReactNode }) {
  return (
    <Box
      sx={{
        color: "text.secondary",
        lineHeight: `${strataType.body.lineHeight}px`,
        "& summary": {
          cursor: "pointer",
          overflow: "hidden",
          textOverflow: "ellipsis",
          whiteSpace: "nowrap",
        },
        // It opens to show all of it, also of the line.
        "& details[open] > summary": {
          whiteSpace: "pre-wrap",
          overflowWrap: "anywhere",
        },
        "& code": {
          fontFamily: (theme) => theme.typography.caption.fontFamily,
          fontSize: strataType.path.size,
        },
      }}
    >
      {props.children}
    </Box>
  );
}

function ToolUseLine(props: { toolUse: ToolUse; address: string }) {
  const { toolUse } = props;
  const fetcher = useFetcher<LoadQuickEditOutputResult | SomeErrorNoData>();
  const loaded =
    fetcher.data && "output" in fetcher.data ? fetcher.data.output : undefined;
  const output = loaded ?? toolUse.output;

  return (
    <details>
      <summary>
        <WhatItDid toolUse={toolUse} />
        {toolUse.failed && " · it did not work"}
      </summary>
      {output === null || output === undefined ? (
        toolUse.isGoingOn ? (
          "It is still at it."
        ) : (
          "It was stopped before anything came out."
        )
      ) : output === "" ? (
        "Nothing came out."
      ) : (
        <Box
          component="pre"
          // A region that scrolls has to be reached with the keyboard too.
          tabIndex={0}
          role="region"
          aria-label="What came out"
          sx={{
            margin: 0,
            maxHeight: "24rem",
            overflow: "auto",
            padding: 1,
            border: `1px solid ${strataColors.line}`,
            fontFamily: (theme) => theme.typography.caption.fontFamily,
            fontSize: strataType.path.size,
          }}
        >
          {output}
        </Box>
      )}
      {fetcher.data && "globalError" in fetcher.data && (
        <Alert severity="error">{fetcher.data.globalError}</Alert>
      )}
      {toolUse.cut_off && loaded === undefined && (
        <Button
          disabled={fetcher.state !== "idle"}
          onClick={() =>
            void fetcher.load(`${props.address}/outputs/${toolUse.eventId}`)
          }
        >
          Show all of it
        </Button>
      )}
    </details>
  );
}

/** What the agent did, as in "Read `README.md`". */
function WhatItDid({ toolUse }: { toolUse: ToolUse }) {
  return (
    <>
      {verbOf(toolUse.tool)}{" "}
      {toolUse.about !== "" && <code>{toolUse.about}</code>}
    </>
  );
}

/** What people call the use of a tool. One that is not known here has its own name. */
function verbOf(tool: string): string {
  switch (tool) {
    case "Read":
      return "Read";
    case "Write":
      return "Wrote";
    case "Edit":
      return "Changed";
    case "Bash":
      return "Ran";
    case "Glob":
    case "Grep":
      return "Looked for";
    default:
      return tool;
  }
}
