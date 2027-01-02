"""What a worker does with its run."""

import asyncio
import logging
from collections import deque
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.realm.realm import RealmCodecRegistry
from jupiter.framework.run.agent.agent import (
    Agent,
    AgentActivity,
    AgentConversation,
    QuestionDroppedError,
)
from jupiter.framework.run.agent.outcome import AgentOutcome
from jupiter.framework.run.agent.question import AgentQuestion
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.agent.tool_use import AgentToolUse
from jupiter.framework.run.agent.turn_end import AgentTurnEnd
from jupiter.framework.run.agent.writing import AgentWriting
from jupiter.framework.run.agent_use_case import AnyAgentUseCase
from jupiter.framework.run.bus.bus import RunBus, RunBusError
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.command_status import RunCommandStatus
from jupiter.framework.run.message.command_changed import RunCommandChanged
from jupiter.framework.run.message.command_given import RunCommandGiven
from jupiter.framework.run.message.events_saved import RunEventsSaved
from jupiter.framework.run.message.input import RunInput
from jupiter.framework.run.message.turn_ended import RunTurnEnded
from jupiter.framework.run.message.worker_sign import RunWorkerSign
from jupiter.framework.run.message.worker_start import RunWorkerStart
from jupiter.framework.run.payload import RunPayload
from jupiter.framework.run.runner.outbox import RunOutbox
from jupiter.framework.run.runner.pace import RunPace
from jupiter.framework.time_provider import TimeProvider
from jupiter.framework.value import CompositeValue

LOGGER = logging.getLogger(__name__)


@dataclass
class _Asked:
    """A question of the agent, which waits for somebody to answer."""

    question: AgentQuestion
    over: asyncio.Event = field(default_factory=asyncio.Event)
    # Not there if nobody will give one.
    answer: str | None = None

    def end(self, answer: str | None) -> None:
        """Have the agent go on, with the answer or without."""
        self.answer = answer
        self.over.set()


@dataclass(frozen=True)
class _AgentGone:
    """The agent cannot be talked to any more."""

    problem: str


class RunRunner:
    """What a worker does with its run: it has an agent do what the run is told.

    All that comes in, from the server and from the agent, goes through one queue, and is
    dealt with one after the other.
    """

    _bus: Final[RunBus]
    _agent: Final[Agent]
    _use_cases: Final[Mapping[str, type[AnyAgentUseCase]]]
    _codecs: Final[RealmCodecRegistry]
    _run_ref_id: Final[EntityId]
    _epoch: Final[int]
    _folder: Final[Path]
    _pace: Final[RunPace]
    _outbox: Final[RunOutbox]
    _queue: Final[
        asyncio.Queue[
            RunCommandGiven | AgentActivity | AgentOutcome | _Asked | _AgentGone
        ]
    ]
    # What the server said that it did not get to yet, and how far it got.
    _told: Final[deque[tuple[str, RunInput]]]
    _heard_through: str | None
    # The numbers of the commands that came already.
    _seen: Final[set[int]]
    # Not there before the agent is.
    _conversation: AgentConversation | None
    # What the agent is told at its next step.
    _held: list[RunCommandGiven]
    _working: bool
    _asked: _Asked | None
    # It waited for an answer for too long, and is about to leave without one.
    _gave_up_waiting: bool
    # What the agent wrote of what it did not say yet.
    _unfinished: str

    def __init__(
        self,
        bus: RunBus,
        agent: Agent,
        use_cases: Mapping[str, type[AnyAgentUseCase]],
        codecs: RealmCodecRegistry,
        time_provider: TimeProvider,
        *,
        run_ref_id: EntityId,
        epoch: int,
        folder: Path,
        pace: RunPace | None = None,
    ) -> None:
        """Constructor."""
        self._bus = bus
        self._agent = agent
        self._use_cases = use_cases
        self._codecs = codecs
        self._run_ref_id = run_ref_id
        self._epoch = epoch
        self._folder = folder
        self._pace = pace or RunPace()
        self._outbox = RunOutbox(bus, run_ref_id, epoch, time_provider, self._pace)
        self._queue = asyncio.Queue()
        self._told = deque()
        self._heard_through = None
        self._seen = set()
        self._conversation = None
        self._held = []
        self._working = False
        self._asked = None
        self._gave_up_waiting = False
        self._unfinished = ""

    async def work(self) -> None:
        """Work until there was nothing to do for a while, or the agent is gone."""
        start = await self._wait_for_start()
        use_case = self._use_cases[start.use_case]
        brief = start.brief.unpack(self._codecs, use_case.brief_type())
        tasks = [
            asyncio.create_task(self._listen()),
            asyncio.create_task(self._outbox.keep_sending()),
        ]
        try:
            try:
                await self._work_with_agent(start, use_case, brief)
            except Exception as err:
                LOGGER.exception("The agent of run %s broke", self._run_ref_id)
                # The next worker would only break on it again.
                for command in start.commands:
                    if command.number not in self._seen:
                        self._change(command, RunCommandStatus.DROPPED)
                await self._end_turn(
                    use_case, brief, AgentOutcome.failed(str(err) or repr(err))
                )
            self._outbox.put(RunWorkerSign(leaving=True))
            if not await self._outbox.wait_until_saved():
                LOGGER.warning("Left before all of run %s was saved", self._run_ref_id)
        finally:
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
        try:
            await self._outbox.send()
        except RunBusError:
            LOGGER.warning("Could not say goodbye to run %s", self._run_ref_id)

    async def _wait_for_start(self) -> RunWorkerStart:
        """What it starts with. What is there before that is for the workers before it."""
        while True:
            message = await self._hear_server()
            if isinstance(message, RunWorkerStart) and message.epoch == self._epoch:
                return message

    async def _listen(self) -> None:
        """Take in all that the server says."""
        while True:
            match message := await self._hear_server():
                case RunEventsSaved(through=through):
                    self._outbox.saved(through)
                case RunCommandGiven(epoch=self._epoch):
                    self._queue.put_nowait(message)
                case _:
                    # It is for another worker.
                    pass

    async def _hear_server(self) -> RunWorkerStart | RunCommandGiven | RunEventsSaved:
        """The next thing that the server said."""
        while not self._told:
            try:
                self._told.extend(
                    await self._bus.told_worker(
                        self._run_ref_id, self._heard_through, self._pace.between_signs
                    )
                )
            except RunBusError:
                LOGGER.warning("Could not hear what run %s is told", self._run_ref_id)
                await asyncio.sleep(self._pace.before_retry)
        self._heard_through, message = self._told.popleft()
        return message.what

    async def _work_with_agent(
        self,
        start: RunWorkerStart,
        use_case: type[AnyAgentUseCase],
        brief: CompositeValue,
    ) -> None:
        """Have the agent do all that there is to do, until there is nothing more."""
        await use_case.set_up(brief, self._folder)
        # A conversation starts with what the use case has to say, whatever comes first.
        first_prompt = "" if start.memory else use_case.first_prompt(brief)
        for command in start.commands:
            self._queue.put_nowait(command)
        async with self._agent.converse(
            use_case.options(brief, self._folder),
            self._folder,
            cost_limit_usd=start.cost_left_usd,
            memory=start.memory,
            ask=self._ask,
        ) as conversation:
            self._conversation = conversation
            hearing = asyncio.create_task(self._hear_agent(conversation))
            try:
                while (what := await self._next(conversation)) is not None:
                    match what:
                        case _AgentGone(problem=problem):
                            raise Exception(problem)
                        case _Asked():
                            self._asked = what
                            self._outbox.put(what.question)
                        case AgentOutcome():
                            await self._end_turn(use_case, brief, what)
                            # With more to spend it needs to start again.
                            if (
                                self._gave_up_waiting
                                or what.end == AgentTurnEnd.AT_LIMIT
                            ):
                                return
                        case RunCommandGiven():
                            await self._take(conversation, what)
                        case _:
                            self._watch(what)
                    # It gets what was held once it is between two steps, or done.
                    between_steps = (
                        isinstance(what, AgentToolUse) and what.output is not None
                    )
                    if self._held and (between_steps or not self._working):
                        held, self._held = self._held, []
                        for command in held:
                            self._change(command, RunCommandStatus.TAKEN)
                        self._working = True
                        texts = [first_prompt, *(command.text for command in held)]
                        first_prompt = ""
                        await conversation.say("\n\n".join(filter(None, texts)))
            finally:
                hearing.cancel()
                await asyncio.gather(hearing, return_exceptions=True)

    async def _next(
        self, conversation: AgentConversation
    ) -> RunCommandGiven | AgentActivity | AgentOutcome | _Asked | _AgentGone | None:
        """What to deal with next, or nothing if nothing came for too long."""
        waits_for_people = not self._working or self._asked is not None
        try:
            async with asyncio.timeout(self._pace.idle if waits_for_people else None):
                return await self._queue.get()
        except TimeoutError:
            if self._asked is None:
                return None
        # The turn has to end first, so that another worker can go on with the answer.
        self._gave_up_waiting = True
        await self._stop(conversation)
        return await self._queue.get()

    async def _hear_agent(self, conversation: AgentConversation) -> None:
        """Take in all that the agent says and does."""
        try:
            async for what in conversation.hear():
                self._queue.put_nowait(what)
            self._queue.put_nowait(_AgentGone("The agent left"))
        except Exception as err:
            LOGGER.exception("Cannot hear the agent of run %s", self._run_ref_id)
            self._queue.put_nowait(_AgentGone(str(err) or repr(err)))

    async def _ask(self, question: AgentQuestion) -> str:
        """Ask somebody, for the agent."""
        asked = _Asked(question)
        self._queue.put_nowait(asked)
        await asked.over.wait()
        if asked.answer is None:
            raise QuestionDroppedError("Nobody is going to answer")
        return asked.answer

    async def _take(
        self, conversation: AgentConversation, command: RunCommandGiven
    ) -> None:
        """Deal with something that the run was told, unless it came before."""
        if command.number in self._seen:
            return
        self._seen.add(command.number)
        if command.what == RunCommandKind.STOP:
            if not self._working:
                # The agent was done just before it came.
                self._change(command, RunCommandStatus.DROPPED)
                return
            self._change(command, RunCommandStatus.TAKEN)
            self._drop_held()
            await self._stop(conversation)
        elif (
            command.what == RunCommandKind.ANSWER
            and self._asked is not None
            and self._asked.question.question_id == command.question_id
        ):
            self._change(command, RunCommandStatus.TAKEN)
            self._end_question(command.text)
        else:
            # An answer that comes to another worker than the one that asked is this too.
            self._held.append(command)

    async def _stop(self, conversation: AgentConversation) -> None:
        """Have the agent stop, which then ends its turn."""
        await conversation.interrupt()
        self._end_question(None)

    def _end_question(self, answer: str | None) -> None:
        """Have the agent wait for an answer no longer, if it did."""
        if self._asked is not None:
            self._asked.end(answer)
            self._asked = None

    def _watch(self, activity: AgentActivity) -> None:
        """Tell others what the agent does."""
        if isinstance(activity, AgentWriting):
            self._unfinished += activity.text
        elif isinstance(activity, AgentSaid):
            self._unfinished = ""
        self._outbox.put(activity)

    async def _end_turn(
        self,
        use_case: type[AnyAgentUseCase],
        brief: CompositeValue,
        outcome: AgentOutcome,
    ) -> None:
        """Say how a turn ended, and give what came out."""
        if self._unfinished:
            self._outbox.put(AgentSaid(self._unfinished, cut_off=True))
            self._unfinished = ""
        self._end_question(None)
        self._working = False
        if self._gave_up_waiting and outcome.end == AgentTurnEnd.STOPPED:
            outcome = replace(outcome, end=AgentTurnEnd.ASKED)
        result, memory = None, None
        try:
            if self._conversation is not None:
                memory = self._conversation.remember()
            result = RunPayload.pack(
                self._codecs, await use_case.collect(brief, outcome, self._folder)
            )
        except Exception as err:
            LOGGER.exception("Could not get at the result of run %s", self._run_ref_id)
            outcome = replace(
                outcome, end=AgentTurnEnd.FAILED, problem=str(err) or repr(err)
            )
        if outcome.end != AgentTurnEnd.DONE:
            self._drop_held()
        self._outbox.put(RunTurnEnded(outcome, result, memory))

    def _drop_held(self) -> None:
        """Say of what the agent did not get to that it never will."""
        for command in self._held:
            self._change(command, RunCommandStatus.DROPPED)
        self._held = []

    def _change(self, command: RunCommandGiven, status: RunCommandStatus) -> None:
        """Say what became of something that the run was told."""
        self._outbox.put(RunCommandChanged(number=command.number, status=status))
