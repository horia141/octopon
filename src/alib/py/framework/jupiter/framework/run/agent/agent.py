"""What does the work of a run."""

import abc
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import AbstractAsyncContextManager
from pathlib import Path

from jupiter.framework.run.agent.options import AgentOptions
from jupiter.framework.run.agent.outcome import AgentOutcome
from jupiter.framework.run.agent.plan import AgentPlan
from jupiter.framework.run.agent.question import AgentQuestion
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.agent.tool_use import AgentToolUse
from jupiter.framework.run.agent.writing import AgentWriting

# What an agent lets others hear while it works.
AgentActivity = AgentWriting | AgentSaid | AgentToolUse | AgentPlan

# Gives the answer, however long that takes.
AskSomebody = Callable[[AgentQuestion], Awaitable[str]]


class QuestionDroppedError(Exception):
    """Error raised when nobody will answer a question, as the agent is to stop."""


class AgentConversation(abc.ABC):
    """An agent that works in a folder, for as long as somebody talks to it."""

    @abc.abstractmethod
    async def say(self, text: str) -> None:
        """Tell it something, which starts a turn.

        If it is working, it hears that after the step that it is at, and there is no
        other turn for it.
        """

    @abc.abstractmethod
    async def interrupt(self) -> None:
        """Have it stop what it is doing. The turn then ends as any other."""

    @abc.abstractmethod
    def hear(self) -> AsyncIterator[AgentActivity | AgentOutcome]:
        """All that it says and does from now on, with an outcome at the end of each turn.

        It ends only if the agent is gone, which an error can say more about.
        """

    @abc.abstractmethod
    def remember(self) -> str | None:
        """All that it knows of this conversation, for going on with it later.

        Only the same kind of agent can read it. There is none before the first turn, or if
        it is too much to keep.
        """


class Agent(abc.ABC):
    """What does the work of a run."""

    @abc.abstractmethod
    def converse(
        self,
        options: AgentOptions,
        folder: Path,
        *,
        cost_limit_usd: float,
        memory: str | None,
        ask: AskSomebody,
    ) -> AbstractAsyncContextManager[AgentConversation]:
        """Have it work in a folder, and go on with the conversation that it remembers, if any."""
