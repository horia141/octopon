"""Claude, as the agent that Claude Code is."""

import asyncio
import base64
import json
import logging
import zlib
from collections import defaultdict
from collections.abc import AsyncIterator, Mapping
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Final, TypedDict, cast
from uuid import uuid4

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    Message,
    PermissionResult,
    PermissionResultAllow,
    PermissionResultDeny,
    ResultMessage,
    SessionKey,
    SessionListSubkeysKey,
    SessionStore,
    SessionStoreEntry,
    StreamEvent,
    TextBlock,
    ThinkingBlock,
    ToolPermissionContext,
    ToolResultBlock,
    ToolUseBlock,
    UserMessage,
)
from jupiter.framework.run.agent.agent import (
    Agent,
    AgentActivity,
    AgentConversation,
    AskSomebody,
    QuestionDroppedError,
)
from jupiter.framework.run.agent.options import AgentOptions
from jupiter.framework.run.agent.outcome import AgentOutcome
from jupiter.framework.run.agent.plan import AgentPlan
from jupiter.framework.run.agent.plan_step import AgentPlanStep
from jupiter.framework.run.agent.question import AgentQuestion
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.agent.tool_use import AgentToolUse
from jupiter.framework.run.agent.turn_end import AgentTurnEnd
from jupiter.framework.run.agent.writing import AgentWriting

LOGGER = logging.getLogger(__name__)

_ASK_TOOL: Final[str] = "AskUserQuestion"
_PLAN_TOOL: Final[str] = "TodoWrite"
# Not those for what only its own terminal has, such as modes and schedules.
_TOOLS: Final[list[str]] = [
    "Agent",
    _ASK_TOOL,
    "Bash",
    "Edit",
    "Glob",
    "Grep",
    "Read",
    _PLAN_TOOL,
    "WebSearch",
    "Write",
]
_ENV: Final[dict[str, str]] = {
    # It remembers a conversation, and nothing besides.
    "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
    # So that a turn is over when it says so.
    "CLAUDE_CODE_DISABLE_BACKGROUND_TASKS": "1",
    # These two are about the same, and we show the first.
    "CLAUDE_CODE_ENABLE_TODO_TOOLS": "1",
    "CLAUDE_CODE_ENABLE_TASKS": "0",
}
# It does not start with less.
_LEAST_LIMIT_USD: Final[float] = 0.01
# What says best what a tool is used on, for those that have several of these.
_ABOUT_KEYS: Final[tuple[str, ...]] = (
    "file_path",
    "command",
    "pattern",
    "query",
    "description",
)
_LONGEST_ABOUT: Final[int] = 200
# In letters. More would be a burden on everything that it goes through.
_LARGEST_MEMORY: Final[int] = 20 * 2**20


class _Choice(TypedDict):
    label: str
    description: str


class _Question(TypedDict):
    question: str
    options: list[_Choice]
    multiSelect: bool


class _Todo(TypedDict):
    content: str
    status: str


class _Kept(TypedDict):
    session_id: str | None
    files: dict[str, list[SessionStoreEntry]]


class ClaudeAgent(Agent):
    """Claude, as the agent that Claude Code is.

    It may do all that this program can, without asking. So it has to run where that is
    fine, such as in a container of its own.
    """

    _model: Final[str]
    _env: Final[dict[str, str]]

    def __init__(
        self, model: str, api_key: str, *, more_env: Mapping[str, str] | None = None
    ) -> None:
        """Constructor."""
        self._model = model
        self._env = {**_ENV, "ANTHROPIC_API_KEY": api_key, **(more_env or {})}

    @asynccontextmanager
    async def converse(
        self,
        options: AgentOptions,
        folder: Path,
        *,
        cost_limit_usd: float,
        memory: str | None,
        ask: AskSomebody,
    ) -> AsyncIterator[AgentConversation]:
        """Have it work in a folder."""
        transcript = _Transcript(memory)
        conversation = _ClaudeConversation(folder, transcript, ask)
        async with ClaudeSDKClient(
            ClaudeAgentOptions(
                cwd=folder,
                env=self._env,
                model=self._model,
                max_budget_usd=max(cost_limit_usd, _LEAST_LIMIT_USD),
                tools=_TOOLS,
                can_use_tool=conversation.may_use,
                system_prompt={
                    "type": "preset",
                    "preset": "claude_code",
                    "append": options.instructions,
                },
                # What is in the folder says how to work on it. What is on this machine does not.
                setting_sources=["project"],
                strict_mcp_config=True,
                include_partial_messages=True,
                # What people say is not for the command line, even if it starts with a slash.
                verbatim_prompts=True,
                # Some of what one can have is optional.
                session_store=cast(SessionStore, transcript),
                resume=transcript.session_id,
                stderr=lambda line: LOGGER.warning("Claude: %s", line),
            )
        ) as client:
            conversation.start(client)
            yield conversation


class _ClaudeConversation(AgentConversation):
    """A conversation with Claude."""

    _folder: Final[Path]
    _transcript: "Final[_Transcript]"
    _ask: Final[AskSomebody]
    _client: ClaudeSDKClient
    # What it was told and is not done with, by the ids that we gave that.
    _open: Final[set[str]]
    _stopping: bool
    # Of all turns so far, as it counts them together.
    _cost_usd: float
    _tool_uses: Final[dict[str, AgentToolUse]]
    # Whether others heard already that it is about to ask something.
    _heard_of: Final[defaultdict[str, asyncio.Event]]

    def __init__(
        self, folder: Path, transcript: "_Transcript", ask: AskSomebody
    ) -> None:
        """Constructor."""
        self._folder = folder
        self._transcript = transcript
        self._ask = ask
        self._open = set()
        self._stopping = False
        self._cost_usd = 0.0
        self._tool_uses = {}
        self._heard_of = defaultdict(asyncio.Event)

    def start(self, client: ClaudeSDKClient) -> None:
        """Talk through this from now on."""
        self._client = client

    async def say(self, text: str) -> None:
        """Tell it something."""
        message_id = str(uuid4())
        self._open.add(message_id)

        async def messages() -> AsyncIterator[dict[str, object]]:
            yield {
                "type": "user",
                "message": {"role": "user", "content": text},
                "parent_tool_use_id": None,
                "uuid": message_id,
            }

        await self._client.query(messages())

    async def interrupt(self) -> None:
        """Have it stop what it is doing."""
        if self._open:
            self._stopping = True
            await self._client.interrupt()

    async def hear(self) -> AsyncIterator[AgentActivity | AgentOutcome]:
        """All that it says and does from now on."""
        async for message in self._client.receive_messages():
            if isinstance(message, ResultMessage):
                outcome = await self._end_turn(message)
                if outcome is not None:
                    yield outcome
                continue
            for activity in self._activities(message):
                yield activity
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, ToolUseBlock) and block.name == _ASK_TOOL:
                        self._heard_of[block.id].set()

    def remember(self) -> str | None:
        """All that was said and done, in its own words."""
        return self._transcript.to_text()

    async def may_use(
        self, tool: str, tool_input: dict[str, object], context: ToolPermissionContext
    ) -> PermissionResult:
        """Let it use any tool. This is also where it asks its questions."""
        if tool != _ASK_TOOL:
            return PermissionResultAllow()
        tool_use_id = context.tool_use_id or ""
        # It comes here by another way than what it says, so this could overtake that.
        await self._heard_of[tool_use_id].wait()
        questions = cast(list[_Question], tool_input["questions"])
        answers = {}
        try:
            for number, question in enumerate(questions, 1):
                answers[question["question"]] = await self._ask(
                    AgentQuestion(
                        question_id=f"{tool_use_id}-{number}",
                        text=_question_text(question),
                        choices=[choice["label"] for choice in question["options"]],
                    )
                )
        except QuestionDroppedError as err:
            return PermissionResultDeny(message=str(err), interrupt=True)
        return PermissionResultAllow(
            updated_input={"questions": questions, "answers": answers}
        )

    async def _end_turn(self, message: ResultMessage) -> AgentOutcome | None:
        """How a turn ended, unless it goes on with something else that it was told."""
        self._open.difference_update(message.user_message_uuids or [])
        at_limit = message.subtype == "error_max_budget_usd"
        if self._open and not at_limit:
            if self._stopping:
                # It only stopped what it was at, and would now do what it was told after that.
                await self._client.interrupt()
            return None
        self._open.clear()
        stopping, self._stopping = self._stopping, False
        problem = ""
        if message.is_error and (
            stopping or (message.terminal_reason or "").startswith("aborted")
        ):
            end = AgentTurnEnd.STOPPED
        elif at_limit:
            end = AgentTurnEnd.AT_LIMIT
        elif (
            message.is_error
            or message.subtype != "success"
            or message.stop_reason in ("refusal", "max_tokens")
        ):
            end = AgentTurnEnd.FAILED
            problem = (
                "; ".join(message.errors or [])
                or (message.is_error and message.result)
                or message.stop_reason
                or message.subtype
            )
        else:
            end = AgentTurnEnd.DONE
        before, self._cost_usd = self._cost_usd, message.total_cost_usd or 0.0
        return AgentOutcome(
            end=end, problem=problem, cost_usd=max(0.0, self._cost_usd - before)
        )

    def _activities(self, message: Message) -> list[AgentActivity]:
        """What is for others in something that it said or did."""
        match message:
            case StreamEvent(
                event={"delta": {"type": "text_delta", "text": str(text)}},
                parent_tool_use_id=None,
            ) | StreamEvent(
                event={"delta": {"type": "thinking_delta", "thinking": str(text)}},
                parent_tool_use_id=None,
            ) if text:
                return [AgentWriting(text)]
            # An error of its model is in the outcome too.
            case AssistantMessage(error=None):
                is_helper = message.parent_tool_use_id is not None
                activities = [
                    self._activity(block, is_helper) for block in message.content
                ]
                return [activity for activity in activities if activity is not None]
            case UserMessage(content=list(blocks)):
                return [
                    self._tool_used(block)
                    for block in blocks
                    if isinstance(block, ToolResultBlock)
                    and block.tool_use_id in self._tool_uses
                ]
            case _:
                return []

    def _activity(self, block: object, is_helper: bool) -> AgentActivity | None:
        """What is for others in a part of a message, which one of its helpers can have said."""
        match block:
            # Of what it thinks we only get what it has to say about how far it is.
            case TextBlock(text=text) | ThinkingBlock(thinking=text):
                # What a helper says is for the agent.
                return AgentSaid(text) if text.strip() and not is_helper else None
            case ToolUseBlock(name=name) if name == _PLAN_TOOL:
                todos = cast(list[_Todo], block.input.get("todos", []))
                return None if is_helper else _plan(todos)
            case ToolUseBlock(name=name) if name != _ASK_TOOL:
                tool_use = AgentToolUse(
                    tool_use_id=block.id,
                    tool=block.name,
                    about=self._about(block.input),
                    output=None,
                )
                self._tool_uses[block.id] = tool_use
                return tool_use
            case _:
                return None

    def _about(self, tool_input: Mapping[str, object]) -> str:
        """What a tool is used on, in a line."""
        found = next(
            (str(tool_input[it]) for it in _ABOUT_KEYS if it in tool_input), ""
        )
        line = " ".join(found.replace(f"{self._folder}/", "").split())
        if len(line) > _LONGEST_ABOUT:
            line = line[: _LONGEST_ABOUT - 1] + "…"
        return line

    def _tool_used(self, block: ToolResultBlock) -> AgentToolUse:
        """A tool that is done, with its output."""
        before = self._tool_uses.pop(block.tool_use_id)
        if self._stopping:
            # It says what the agent is to make of that, and nothing of the tool.
            output = ""
        elif isinstance(block.content, list):
            output = "\n".join(str(it["text"]) for it in block.content if "text" in it)
        else:
            output = block.content or ""
        return AgentToolUse(
            tool_use_id=before.tool_use_id,
            tool=before.tool,
            about=before.about,
            output=output,
            failed=bool(block.is_error),
        )


def _question_text(question: _Question) -> str:
    """A question, with what it says about the choices."""
    lines = [question["question"]]
    lines += [
        f"- {choice['label']}: {choice['description']}"
        for choice in question["options"]
        if choice.get("description")
    ]
    if question.get("multiSelect"):
        lines.append("It can be several of these.")
    return "\n".join(lines)


def _plan(todos: list[_Todo]) -> AgentPlan:
    """Its list of what to do."""
    return AgentPlan(
        [
            AgentPlanStep(
                what=todo["content"],
                started=todo["status"] != "pending",
                done=todo["status"] == "completed",
            )
            for todo in todos
        ]
    )


class _Transcript:
    """All that was said and done in one conversation, as Claude Code writes it down.

    That is in several files: one for Claude, and one for each of its helpers.
    """

    session_id: str | None
    _files: Final[dict[str, list[SessionStoreEntry]]]

    def __init__(self, memory: str | None) -> None:
        """Constructor, for a new conversation or what is known of an earlier one."""
        kept = _Kept(session_id=None, files={})
        if memory is not None:
            kept = json.loads(zlib.decompress(base64.b64decode(memory)))
        self.session_id = kept["session_id"]
        self._files = kept["files"]

    def to_text(self) -> str | None:
        """All of it, if there is something and it is not too much."""
        if self.session_id is None:
            return None
        kept = _Kept(session_id=self.session_id, files=self._files)
        text = base64.b64encode(zlib.compress(json.dumps(kept).encode())).decode()
        if len(text) > _LARGEST_MEMORY:
            LOGGER.warning("This conversation is too long to remember")
            return None
        return text

    async def append(self, key: SessionKey, entries: list[SessionStoreEntry]) -> None:
        """Add what was said and done since the last time."""
        self.session_id = key["session_id"]
        self._files.setdefault(key.get("subpath", ""), []).extend(entries)

    async def load(self, key: SessionKey) -> list[SessionStoreEntry] | None:
        """What is in one of the files."""
        return self._files.get(key.get("subpath", ""))

    async def list_subkeys(self, key: SessionListSubkeysKey) -> list[str]:
        """Which helpers there were."""
        return [name for name in self._files if name]
