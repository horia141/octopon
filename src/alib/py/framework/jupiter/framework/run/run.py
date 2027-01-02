"""The work of an agent."""

import abc
from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.entity import (
    ContainsMany,
    IsRefId,
    RootEntity,
    create_entity_action,
    entity,
    update_entity_action,
)
from jupiter.framework.errors import InputValidationError
from jupiter.framework.run.agent.question import AgentQuestion
from jupiter.framework.run.agent.turn_end import AgentTurnEnd
from jupiter.framework.run.command import RunCommand
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.command_status import RunCommandStatus
from jupiter.framework.run.message.command_changed import RunCommandChanged
from jupiter.framework.run.message.event import RunEvent
from jupiter.framework.run.message.turn_ended import RunTurnEnded
from jupiter.framework.run.payload import RunPayload
from jupiter.framework.run.status import RunStatus
from jupiter.framework.storage.repository import (
    EntityNotFoundError,
    RootEntityRepository,
)

_AFTER_A_TURN: Final[dict[AgentTurnEnd, RunStatus]] = {
    AgentTurnEnd.DONE: RunStatus.IDLE,
    AgentTurnEnd.STOPPED: RunStatus.STOPPED,
    AgentTurnEnd.ASKED: RunStatus.ASKING,
    AgentTurnEnd.AT_LIMIT: RunStatus.AT_LIMIT,
    AgentTurnEnd.FAILED: RunStatus.FAILED,
}


@entity
class Run(RootEntity):
    """One execution of a use case that an agent works for.

    It belongs to whatever its use case is about, which has its id. What is the same for all
    of them is here: what the agent was told, how far it is, and what it costs.
    """

    # The name of its class.
    use_case: str
    status: RunStatus
    # What the use case worked out for the agent. Not there only while it does.
    brief: RunPayload | None
    # Of the worker that has it, or had it last. 0 before the first one.
    epoch: int
    # The conversation that the next worker goes on with.
    session_id: str | None
    cost_limit_usd: float
    cost_usd: float
    # How many commands it was given.
    command_count: int

    commands = ContainsMany(RunCommand, run_ref_id=IsRefId())

    @property
    def cost_left_usd(self) -> float:
        """What it may still cost."""
        return max(0.0, self.cost_limit_usd - self.cost_usd)

    @staticmethod
    @create_entity_action
    def new_run(ctx: DomainContext, use_case: str, cost_limit_usd: float) -> "Run":
        """Create a run, which nobody told anything yet."""
        return Run._create(
            ctx,
            use_case=use_case,
            status=RunStatus.QUEUED,
            brief=None,
            epoch=0,
            session_id=None,
            cost_limit_usd=cost_limit_usd,
            cost_usd=0.0,
            command_count=0,
        )

    @update_entity_action
    def start_from(self, ctx: DomainContext, brief: RunPayload) -> "Run":
        """Say what its agent gets."""
        return self._new_version(ctx, brief=brief)

    @update_entity_action
    def take_command(self, ctx: DomainContext, kind: RunCommandKind) -> "Run":
        """Make room for a command, if this is the time for one of its kind."""
        if self.status == RunStatus.ENDED:
            raise InputValidationError("This is over")
        status = RunStatus.QUEUED
        if kind == RunCommandKind.STOP:
            if self.status not in (
                RunStatus.QUEUED,
                RunStatus.WORKING,
                RunStatus.ASKING,
            ):
                raise InputValidationError("There is nothing to stop")
            # It is so once the agent did.
            status = self.status
        elif kind == RunCommandKind.ANSWER:
            if self.status != RunStatus.ASKING:
                raise InputValidationError("There is no question to answer")
        elif self.status == RunStatus.ASKING:
            raise InputValidationError("There is a question to answer first")
        elif self.status == RunStatus.AT_LIMIT:
            raise InputValidationError("This reached the limit of what it may cost")
        elif self.status == RunStatus.WORKING:
            status = self.status
        return self._new_version(
            ctx, status=status, command_count=self.command_count + 1
        )

    @update_entity_action
    def give_to_worker(self, ctx: DomainContext) -> "Run":
        """Have a new worker take over from the one before, if there was one."""
        return self._new_version(ctx, epoch=self.epoch + 1)

    @update_entity_action
    def after(self, ctx: DomainContext, event: RunEvent) -> "Run":
        """How it is after its worker said something.

        What a worker says that another one took over from does not count.
        """
        if event.event_id.epoch != self.epoch or self.status == RunStatus.ENDED:
            return self
        match event.what:
            case RunCommandChanged(status=RunCommandStatus.TAKEN):
                return self._new_version(ctx, status=RunStatus.WORKING)
            case AgentQuestion():
                return self._new_version(ctx, status=RunStatus.ASKING)
            case RunTurnEnded(outcome=outcome):
                return self._new_version(
                    ctx,
                    status=_AFTER_A_TURN[outcome.end],
                    cost_usd=self.cost_usd + outcome.cost_usd,
                    session_id=outcome.session_id or self.session_id,
                )
            case _:
                return self

    @update_entity_action
    def end(self, ctx: DomainContext) -> "Run":
        """Say that nobody needs it any more."""
        return self._new_version(ctx, status=RunStatus.ENDED)


class RunNotFoundError(EntityNotFoundError):
    """Error raised when a run does not exist."""


class RunRepository(RootEntityRepository[Run], abc.ABC):
    """A repository for runs."""

    @abc.abstractmethod
    async def load_locked(self, ref_id: EntityId) -> Run:
        """Load a run, and have others wait who want to change it too.

        People tell it things while its worker says how far it is. So whoever changes it
        loads it with this, and it is theirs until their unit of work is done.
        """
