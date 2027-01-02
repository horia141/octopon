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
from jupiter.framework.run.message.worker_sign import RunWorkerSign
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
# More than this in a row is no accident.
_MOST_LOST_WORKERS: Final[int] = 1


@entity
class Run(RootEntity):
    """One execution of a use case that an agent works for.

    It belongs to whatever its use case is about, which has its id. What is the same for all
    of them is here: what the agent was told, how far it is, and what it costs.
    """

    # The name of its class.
    use_case: str
    status: RunStatus
    # Who it is for and where, in the log of what was done.
    context_str: str
    # What the use case worked out for the agent. Not there only while it does.
    brief: RunPayload | None
    # Of the worker that has it, or had it last. 0 before the first one.
    epoch: int
    has_worker: bool
    # How many workers went away in the middle, since one last got to the end of something.
    lost_worker_count: int
    # What went wrong, if something did.
    problem: str | None
    # The conversation that the next worker goes on with.
    session_id: str | None
    cost_limit_usd: float
    cost_usd: float
    # How many commands it was given.
    command_count: int

    commands = ContainsMany(RunCommand, run_ref_id=IsRefId())

    @property
    def is_at_it(self) -> bool:
        """Whether there is something to stop."""
        return self.status in (RunStatus.QUEUED, RunStatus.WORKING, RunStatus.ASKING)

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
            context_str=ctx.context_str,
            brief=None,
            epoch=0,
            has_worker=False,
            lost_worker_count=0,
            problem=None,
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
            if not self.is_at_it:
                raise InputValidationError("There is nothing to stop")
            # If there is a worker, it says when the agent did.
            status = self.status if self.has_worker else RunStatus.STOPPED
        elif kind == RunCommandKind.ANSWER:
            if self.status != RunStatus.ASKING:
                raise InputValidationError("There is no question to answer")
        elif self.status == RunStatus.ASKING:
            raise InputValidationError("There is a question to answer first")
        elif self.status == RunStatus.AT_LIMIT:
            raise InputValidationError("This reached the limit of what it may cost")
        elif self.status == RunStatus.WORKING:
            status = self.status
        # Whatever went wrong before, it goes on.
        return self._new_version(
            ctx,
            status=status,
            command_count=self.command_count + 1,
            problem=None,
        )

    @update_entity_action
    def let_cost_more(self, ctx: DomainContext, usd: float) -> "Run":
        """Let it cost this much more than it did, if it reached its limit.

        It is then as if somebody had stopped it, and can be told how to go on.
        """
        if self.status != RunStatus.AT_LIMIT:
            raise InputValidationError("This did not reach its limit")
        return self._new_version(
            ctx, status=RunStatus.STOPPED, cost_limit_usd=self.cost_usd + usd
        )

    @update_entity_action
    def give_to_worker(self, ctx: DomainContext) -> "Run":
        """Have a new worker take over from the one before, if there was one."""
        return self._new_version(ctx, epoch=self.epoch + 1, has_worker=True)

    @update_entity_action
    def after(self, ctx: DomainContext, event: RunEvent) -> "Run":
        """How it is after its worker said something.

        What a worker says that another one took over from does not count.
        """
        if not self.counts(event):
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
                    lost_worker_count=0,
                    problem=outcome.problem or None,
                )
            case RunWorkerSign(leaving=True):
                return self._new_version(ctx, has_worker=False)
            case _:
                return self

    def counts(self, event: RunEvent) -> bool:
        """Whether something that a worker said is from the one that has it now."""
        return event.event_id.epoch == self.epoch and self.status != RunStatus.ENDED

    @update_entity_action
    def wait_for_worker(self, ctx: DomainContext) -> "Run":
        """Say that there is something that no agent knows of yet."""
        return self._new_version(ctx, status=RunStatus.QUEUED)

    @update_entity_action
    def stop_without_worker(self, ctx: DomainContext) -> "Run":
        """Stop it, where there is no agent to stop."""
        return self._new_version(ctx, status=RunStatus.STOPPED)

    @update_entity_action
    def lose_worker(self, ctx: DomainContext, on_purpose: bool, problem: str) -> "Run":
        """Say that its worker went away without a word, or was stopped on purpose.

        The next one does again what that one was at. If that one goes away by itself too,
        another one would as well.
        """
        if not self.is_at_it:
            return self._new_version(ctx, has_worker=False)
        if on_purpose or self.lost_worker_count < _MOST_LOST_WORKERS:
            return self._new_version(
                ctx,
                has_worker=False,
                status=RunStatus.QUEUED,
                lost_worker_count=self.lost_worker_count + (not on_purpose),
            )
        return self._new_version(
            ctx,
            has_worker=False,
            status=RunStatus.FAILED,
            problem=problem,
            lost_worker_count=0,
        )

    @update_entity_action
    def fail(self, ctx: DomainContext, problem: str) -> "Run":
        """Say that something went wrong which its worker does not know of."""
        if self.status == RunStatus.ENDED:
            return self
        return self._new_version(ctx, status=RunStatus.FAILED, problem=problem)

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

    @abc.abstractmethod
    async def find_to_look_after(self) -> list[Run]:
        """All that have a worker or need one, those that wait the longest first."""

    @abc.abstractmethod
    async def count_at_work(self) -> int:
        """In how many a worker has something to do.

        Until the unit of work is done, whoever else asks this waits. So two cannot both
        start the last one that there is room for.
        """
