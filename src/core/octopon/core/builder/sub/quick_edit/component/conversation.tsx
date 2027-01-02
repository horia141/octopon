import { Alert, Box, Button, Stack } from "@mui/material";
import { QuickEditStatus } from "@octopon/webapi-client";
import { useRef } from "react";
import { useFetcher } from "react-router";

import { Composer } from "#/core/builder/sub/quick_edit/component/composer";
import { ConversationPieceView } from "#/core/builder/sub/quick_edit/component/conversation-piece";
import { Plan } from "#/core/builder/sub/quick_edit/component/plan";
import {
  type QuickEditConversation,
  lastQuestionOf,
  piecesOf,
  planOf,
} from "#/core/builder/sub/quick_edit/conversation";
import {
  isAgentAtIt,
  isQuickEditOver,
  quickEditStatusName,
} from "#/core/builder/sub/quick_edit/status";
import type { ActionResult } from "#/core/infra/action-result";
import { useStayAtEnd } from "#/core/infra/component/use-stay-at-end";

interface ConversationProps {
  conversation: QuickEditConversation;
  moreCostUsd: number;
  /** The address of the quick edit. */
  address: string;
  /** Whether what happens still comes in. */
  isConnected: boolean;
}

/** All that was said and done in a quick edit, and at the end what to say next. */
export function Conversation(props: ConversationProps) {
  const { conversation, address } = props;
  const { quickEdit } = conversation;
  const fetcher = useFetcher<ActionResult<unknown>>();
  const isOver = isQuickEditOver(quickEdit.status);
  const end = useRef<HTMLDivElement>(null);
  // Who opens one that goes on wants to know how far it is, and else what it was about.
  const { isBelow, goToEnd } = useStayAtEnd(end, conversation, !isOver);

  const questionId =
    quickEdit.status === QuickEditStatus.ASKING
      ? lastQuestionOf(conversation)?.question_id
      : undefined;
  const plan = isAgentAtIt(quickEdit.status) ? planOf(conversation) : [];

  function answer(text: string) {
    void fetcher.submit(
      { intent: "answer", questionId: questionId as string, text },
      { method: "post", action: address },
    );
  }

  return (
    <Stack spacing={1.5}>
      {piecesOf(conversation).map((piece) => (
        <ConversationPieceView
          key={piece.key}
          piece={piece}
          address={address}
          openQuestionId={questionId}
          onAnswer={answer}
          inputsEnabled={fetcher.state === "idle"}
        />
      ))}

      {!props.isConnected && (
        <Alert severity="warning">
          What happens does not reach this page now. It keeps trying.
        </Alert>
      )}
      <Plan steps={plan} />
      {!isOver && (
        <Composer
          quickEdit={quickEdit}
          moreCostUsd={props.moreCostUsd}
          address={address}
          fetcher={fetcher}
          questionId={questionId}
        />
      )}
      {isBelow && !isOver && (
        <Button
          variant="contained"
          onClick={goToEnd}
          sx={{ position: "sticky", bottom: 8, alignSelf: "center" }}
        >
          To the end
        </Button>
      )}
      <Box ref={end} sx={{ position: "relative" }}>
        {/* Only how far it is, and not each line that is written. */}
        <Box
          role="status"
          sx={{
            position: "absolute",
            width: "1px",
            height: "1px",
            overflow: "hidden",
            clipPath: "inset(50%)",
            whiteSpace: "nowrap",
          }}
        >
          {quickEditStatusName(quickEdit.status)}
        </Box>
      </Box>
    </Stack>
  );
}
