"""An agent that only pretends."""

import asyncio
from collections.abc import AsyncIterator
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from pathlib import Path
from typing import Final
from uuid import uuid4

from jupiter.framework.run.agent.agent import (
    Agent,
    AgentActivity,
    AgentConversation,
    AskSomebody,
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

# The only file that it changes.
PRETEND_FILE: Final[str] = "PRETEND.md"
_COST_USD: Final[float] = 0.01


class PretendAgent(Agent):
    """An agent that only pretends, and needs no model and no key.

    It writes what it is told in a file. What it does besides depends on the words in there:

    - "question": it asks one
    - "slowly": it takes many steps
    - "break": it is gone in the middle of its work
    - "expensive": it reaches the limit of what it may cost
    """

    _pause_seconds: Final[float]

    def __init__(self, pause_seconds: float = 0.3) -> None:
        """Constructor."""
        self._pause_seconds = pause_seconds

    def converse(
        self,
        options: AgentOptions,
        folder: Path,
        *,
        cost_limit_usd: float,
        memory: str | None,
        ask: AskSomebody,
    ) -> AbstractAsyncContextManager[AgentConversation]:
        """Have it work in a folder."""
        return _conversing(
            _PretendConversation(
                folder, cost_limit_usd, memory, ask, self._pause_seconds
            )
        )


class _PretendConversation(AgentConversation):
    """A conversation with an agent that only pretends."""

    _heard: Final[asyncio.Queue[AgentActivity | AgentOutcome | Exception]]
    # What it was told while it worked.
    _told_meanwhile: Final[list[str]]
    _turn: asyncio.Task[None] | None
    _step_count: int

    def __init__(
        self,
        folder: Path,
        cost_limit_usd: float,
        memory: str | None,
        ask: AskSomebody,
        pause_seconds: float,
    ) -> None:
        """Constructor."""
        self._folder = folder
        self._cost_limit_usd = cost_limit_usd
        self._is_new = memory is None
        self._ask = ask
        self._pause_seconds = pause_seconds
        self._heard = asyncio.Queue()
        self._told_meanwhile = []
        self._turn = None
        self._step_count = 0

    async def say(self, text: str) -> None:
        """Tell it something."""
        if self._turn is None:
            self._turn = asyncio.create_task(self._take_turn(text))
        else:
            self._told_meanwhile.append(text)

    async def interrupt(self) -> None:
        """Have it stop what it is doing."""
        if self._turn is not None:
            self._turn.cancel()

    async def hear(self) -> AsyncIterator[AgentActivity | AgentOutcome]:
        """All that it says and does from now on."""
        while True:
            what = await self._heard.get()
            if isinstance(what, Exception):
                raise what
            yield what

    def remember(self) -> str | None:
        """That there was something before, which is all that it goes by."""
        return None if self._is_new else "There was something"

    async def _take_turn(self, text: str) -> None:
        end = AgentTurnEnd.DONE
        try:
            await self._do(text)
            if "expensive" in text:
                end = AgentTurnEnd.AT_LIMIT
        except asyncio.CancelledError:
            end = AgentTurnEnd.STOPPED
        except Exception as err:  # noqa: BLE001
            self._heard.put_nowait(err)
            return
        self._told_meanwhile.clear()
        self._turn = None
        self._heard.put_nowait(
            AgentOutcome(
                end=end,
                problem="",
                cost_usd=(
                    self._cost_limit_usd if end == AgentTurnEnd.AT_LIMIT else _COST_USD
                ),
            )
        )

    async def _do(self, text: str) -> None:
        """Pretend to do what it is told."""
        await self._speak(
            "I will only pretend to do this." if self._is_new else "I will go on."
        )
        self._is_new = False
        if "question" in text:
            answer = await self._ask(
                AgentQuestion(
                    question_id=f"question-{uuid4()}",
                    text="Which color should it be?",
                    choices=["Red", "Blue"],
                )
            )
            await self._speak(f"It will be this color: {answer}")
        steps = ["Look around", "Write it down"]
        if "slowly" in text:
            steps[1:1] = [f"Think, for the time number {at}" for at in range(1, 21)]
        for at, step in enumerate(steps):
            self._heard.put_nowait(
                AgentPlan(
                    [
                        AgentPlanStep(what=what, started=other <= at, done=other < at)
                        for other, what in enumerate(steps)
                    ]
                )
            )
            if "break" in text:
                raise Exception("The agent that only pretends broke, as it was told to")
            await self._use_tool(step, text if at == len(steps) - 1 else "")
            while self._told_meanwhile:
                await self._speak(f"I heard this: {self._told_meanwhile.pop(0)}")
        await self._speak(f"It is in {PRETEND_FILE} now.")

    async def _speak(self, text: str) -> None:
        for at, word in enumerate(text.split(" ")):
            self._heard.put_nowait(AgentWriting(word if at == 0 else f" {word}"))
            await asyncio.sleep(self._pause_seconds / 5)
        self._heard.put_nowait(AgentSaid(text))
        # So that what it does next, such as asking something, does not overtake it.
        await asyncio.sleep(self._pause_seconds / 5)

    async def _use_tool(self, about: str, to_write: str) -> None:
        self._step_count += 1
        tool_use = AgentToolUse(
            tool_use_id=f"step-{self._step_count}",
            tool="Write" if to_write else "Read",
            about=about,
            output=None,
        )
        self._heard.put_nowait(tool_use)
        await asyncio.sleep(self._pause_seconds)
        if to_write:
            path = self._folder / PRETEND_FILE
            before = path.read_text() if path.exists() else "# Only pretended\n"
            path.write_text(f"{before}\n{to_write}\n")
        self._heard.put_nowait(
            AgentToolUse(
                tool_use_id=tool_use.tool_use_id,
                tool=tool_use.tool,
                about=about,
                output="Done",
            )
        )


@asynccontextmanager
async def _conversing(
    conversation: _PretendConversation,
) -> AsyncIterator[AgentConversation]:
    """A conversation, which ends with what the agent is doing."""
    try:
        yield conversation
    finally:
        await conversation.interrupt()
