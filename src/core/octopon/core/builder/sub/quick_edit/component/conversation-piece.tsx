import { Box, Button, Stack, Typography } from "@mui/material";
import {
  type AgentQuestion,
  type QuickEditMessage,
  RunCommandKind,
  RunCommandStatus,
} from "@octopon/webapi-client";

import { ToolUses } from "#/core/builder/sub/quick_edit/component/tool-uses";
import type { ConversationPiece } from "#/core/builder/sub/quick_edit/conversation";
import { strataColors } from "#/core/infra/component/strata-tokens";

interface ConversationPieceViewProps {
  piece: ConversationPiece;
  /** The address of the quick edit, for what has to be loaded. */
  address: string;
  /** The question that waits for an answer now. */
  openQuestionId: string | undefined;
  onAnswer: (choice: string) => void;
  inputsEnabled: boolean;
}

/** One thing that was said or done. What members said has their name, and nothing else has. */
export function ConversationPieceView(props: ConversationPieceViewProps) {
  const { piece } = props;
  switch (piece.kind) {
    case "message":
      return <Message message={piece.message} />;
    case "said":
      return (
        <div>
          <Typography sx={TEXT}>{piece.text}</Typography>
          {piece.cutOff && <Remark>It was cut off here</Remark>}
        </div>
      );
    case "tool-uses":
      return <ToolUses toolUses={piece.toolUses} address={props.address} />;
    case "note":
      return <Remark>{piece.text}</Remark>;
    case "question":
      return (
        <Question
          question={piece.question}
          isOpen={piece.question.question_id === props.openQuestionId}
          onAnswer={props.onAnswer}
          inputsEnabled={props.inputsEnabled}
        />
      );
  }
}

const TEXT = { whiteSpace: "pre-wrap", overflowWrap: "anywhere" } as const;

function Remark(props: { children: string }) {
  return (
    <Typography variant="caption" component="p" sx={TEXT}>
      {props.children}
    </Typography>
  );
}

function Message({ message }: { message: QuickEditMessage }) {
  const isWaiting = message.status === RunCommandStatus.WAITING;
  if (message.kind === RunCommandKind.STOP) {
    return (
      <Remark>
        {isWaiting
          ? `${message.said_by} asked it to stop`
          : `${message.said_by} stopped it`}
      </Remark>
    );
  }
  return (
    <Box
      sx={{
        paddingLeft: 1.25,
        borderLeft: `2px solid ${strataColors.lineStrong}`,
      }}
    >
      <Typography sx={{ fontWeight: 600 }}>{message.said_by}</Typography>
      <Typography sx={TEXT}>{message.text}</Typography>
      {/* What it starts with is there before anybody can read it, which the status says. */}
      {isWaiting && message.kind !== RunCommandKind.START && (
        <Remark>Not read yet</Remark>
      )}
      {message.status === RunCommandStatus.DROPPED && <Remark>Not read</Remark>}
    </Box>
  );
}

function Question(props: {
  question: AgentQuestion;
  isOpen: boolean;
  onAnswer: (choice: string) => void;
  inputsEnabled: boolean;
}) {
  const { question } = props;
  return (
    <div>
      <Typography sx={TEXT}>{question.text}</Typography>
      {props.isOpen && question.choices.length > 0 && (
        <Stack
          direction="row"
          useFlexGap
          spacing={1}
          role="group"
          aria-label="Answers"
          sx={{ flexWrap: "wrap", marginTop: 1 }}
        >
          {question.choices.map((choice) => (
            <Button
              key={choice}
              variant="outlined"
              disabled={!props.inputsEnabled}
              onClick={() => props.onAnswer(choice)}
            >
              {choice}
            </Button>
          ))}
        </Stack>
      )}
    </div>
  );
}
