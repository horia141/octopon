"""Tests for what a worker does with its run, with an agent that only pretends."""

import asyncio
import logging
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from dataclasses import replace
from pathlib import Path
from typing import TypeVar

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.agent.agent import (
    Agent,
    AgentActivity,
    AgentConversation,
    AskSomebody,
    QuestionDroppedError,
)
from jupiter.framework.run.agent.impl.pretend import PretendAgent
from jupiter.framework.run.agent.options import AgentOptions
from jupiter.framework.run.agent.outcome import AgentOutcome
from jupiter.framework.run.agent.question import AgentQuestion
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.agent.tool_use import AgentToolUse
from jupiter.framework.run.agent.turn_end import AgentTurnEnd
from jupiter.framework.run.agent.writing import AgentWriting
from jupiter.framework.run.bus.bus import RunBus, RunBusError
from jupiter.framework.run.bus.impl.in_memory import InMemoryRunBus
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.command_status import RunCommandStatus
from jupiter.framework.run.message.command_changed import RunCommandChanged
from jupiter.framework.run.message.command_given import RunCommandGiven
from jupiter.framework.run.message.event import RunEvent
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.events_saved import RunEventsSaved
from jupiter.framework.run.message.input import RunInput
from jupiter.framework.run.message.turn_ended import RunTurnEnded
from jupiter.framework.run.message.worker_sign import RunWorkerSign
from jupiter.framework.run.message.worker_start import RunWorkerStart
from jupiter.framework.run.payload import RunPayload
from jupiter.framework.run.run import Run, RunRepository
from jupiter.framework.run.runner.pace import RunPace
from jupiter.framework.run.runner.runner import RunRunner
from jupiter.framework.run.service.tell import TellRunService
from jupiter.framework.run.status import RunStatus
from jupiter.framework.testing.fixed_time_provider import FixedTimeProvider
from jupiter.framework.testing.sample_context import sample_ctx
from jupiter.framework.testing.sample_run_world import (
    BUS_KINDS,
    ReviewBookBrief,
    ReviewBookResult,
    ReviewBookUseCase,
    SampleRunWorld,
    run_bus,
    run_codecs,
)
from jupiter.framework.testing.sample_world import AnySampleWorld

START, SAY, ANSWER, STOP = RunCommandKind
RUN = EntityId("1")
QUICK = RunPace(
    between_batches=0.001,
    between_signs=0.05,
    idle=0.3,
    until_saved=0.3,
    before_retry=0.01,
)
_WhatT = TypeVar("_WhatT")


class Server:
    """What the server does for a run: it tells its worker things, and saves what that says."""

    def __init__(self, bus: RunBus, run_ref_id: EntityId = RUN) -> None:
        """Constructor."""
        self.bus = bus
        self.run_ref_id = run_ref_id
        self.events: list[RunEvent] = []
        self.saves = True

    async def start(
        self,
        *commands: RunCommandGiven,
        epoch: int = 1,
        session_id: str | None = None,
        wish: str = "be kind",
    ) -> None:
        """Give the run to a worker."""
        brief = ReviewBookBrief(book_ref_id=EntityId("5"), wish=wish)
        await self.bus.tell_worker(
            self.run_ref_id,
            RunInput(
                RunWorkerStart(
                    epoch=epoch,
                    use_case="ReviewBookUseCase",
                    brief=RunPayload.pack(run_codecs(), brief),
                    session_id=session_id,
                    cost_left_usd=2.0,
                    commands=list(commands),
                )
            ),
        )

    async def give(self, *commands: RunCommandGiven) -> None:
        """Tell the worker something more."""
        for command in commands:
            await self.bus.tell_worker(self.run_ref_id, RunInput(command))

    async def wait_for(
        self, the_type: type[_WhatT], such: Callable[[_WhatT], bool] = lambda _: True
    ) -> _WhatT:
        """The next thing of a kind that the worker says, and save all up to there."""
        async with asyncio.timeout(5):
            while True:
                after = self.events[-1].event_id if self.events else None
                for event in await self.bus.published(self.run_ref_id, after, 1):
                    self.events.append(event)
                    if self.saves:
                        await self.bus.tell_worker(
                            self.run_ref_id, RunInput(RunEventsSaved(event.event_id))
                        )
                    if isinstance(event.what, the_type) and such(event.what):
                        return event.what

    async def turn_ended(self) -> RunTurnEnded:
        """Wait for the agent not to work any more."""
        return await self.wait_for(RunTurnEnded)

    def said(self) -> list[str]:
        """All that the agent said."""
        return [e.what.text for e in self.events if isinstance(e.what, AgentSaid)]

    def became(self) -> list[tuple[int, RunCommandStatus]]:
        """What became of all that the worker was told."""
        return [
            (e.what.number, e.what.status)
            for e in self.events
            if isinstance(e.what, RunCommandChanged)
        ]


def command(
    number: int,
    what: RunCommandKind,
    text: str = "",
    question_id: str | None = None,
    epoch: int = 1,
) -> RunCommandGiven:
    """Something that the worker is told."""
    return RunCommandGiven(epoch, number, what, text, question_id)


@pytest.fixture(params=BUS_KINDS)
async def server(request: pytest.FixtureRequest) -> AsyncIterator[Server]:
    """The server, on a bus of each kind."""
    async with run_bus(request.param) as bus:
        yield Server(bus)


@asynccontextmanager
async def worker(
    server: Server,
    folder: Path,
    *,
    agent: Agent | None = None,
    epoch: int = 1,
    pace: RunPace = QUICK,
) -> AsyncIterator[asyncio.Task[None]]:
    """A worker that is at it, and is killed at the end if it did not leave."""
    runner = RunRunner(
        server.bus,
        agent or PretendAgent(pause_seconds=0.005),
        {"ReviewBookUseCase": ReviewBookUseCase},
        run_codecs(),
        FixedTimeProvider(),
        run_ref_id=server.run_ref_id,
        epoch=epoch,
        folder=folder,
        pace=pace,
    )
    task = asyncio.create_task(runner.work())
    try:
        yield task
    finally:
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)


def result_of(ended: RunTurnEnded) -> str:
    """What the agent wrote."""
    assert ended.result is not None
    return ended.result.unpack(run_codecs(), ReviewBookResult).text


async def test_it_does_what_the_run_is_about(server: Server, tmp_path: Path) -> None:
    """The use case says what the agent is told first, and what came out."""
    await server.start(command(1, START))
    async with worker(server, tmp_path):
        ended = await server.turn_ended()

    assert ended.outcome.end == AgentTurnEnd.DONE
    assert "Review this: be kind" in result_of(ended)
    assert server.became() == [(1, RunCommandStatus.TAKEN)]


async def test_it_waits_for_what_it_starts_with(server: Server, tmp_path: Path) -> None:
    """It can be there before the server says what the run is about."""
    async with worker(server, tmp_path):
        await asyncio.sleep(0.1)
        await server.start(command(1, START))
        ended = await server.turn_ended()

    assert ended.outcome.end == AgentTurnEnd.DONE


async def test_it_hears_what_was_said_right_after_its_start(
    server: Server, tmp_path: Path
) -> None:
    """It can take longer to start than somebody takes to think of something more."""
    await server.start(command(1, START))
    await server.give(command(2, SAY, "Make it shorter"))
    async with worker(server, tmp_path):
        await server.turn_ended()

    assert server.became() == [(1, RunCommandStatus.TAKEN), (2, RunCommandStatus.TAKEN)]
    assert "I heard this: Make it shorter" in server.said()


async def test_it_can_be_told_more_when_it_is_done(
    server: Server, tmp_path: Path
) -> None:
    """It is the same conversation, so the agent is not told again what it is about."""
    await server.start(command(1, START))
    async with worker(server, tmp_path):
        await server.turn_ended()
        await server.give(command(2, SAY, "Make it shorter"))
        ended = await server.turn_ended()

    assert result_of(ended).endswith("be kind\n\nMake it shorter\n")


async def test_it_can_be_told_more_while_it_works(
    server: Server, tmp_path: Path
) -> None:
    """The agent hears it after the step that it is at, in the same turn."""
    await server.start(command(1, START), wish="slowly")
    async with worker(server, tmp_path):
        await server.wait_for(AgentToolUse)
        await server.give(command(2, SAY, "Make it shorter"))
        await server.turn_ended()

    assert "I heard this: Make it shorter" in server.said()
    assert server.became()[-1] == (2, RunCommandStatus.TAKEN)


async def test_it_can_be_stopped(server: Server, tmp_path: Path) -> None:
    """What the agent was about to hear it never does. Then it can go on."""
    await server.start(command(1, START), wish="slowly")
    async with worker(server, tmp_path):
        await server.wait_for(AgentWriting)
        await server.give(command(2, SAY, "Make it shorter"), command(3, STOP))
        stopped = await server.turn_ended()
        await server.give(command(4, SAY, "Go on"))
        ended = await server.turn_ended()

    assert stopped.outcome.end == AgentTurnEnd.STOPPED
    assert server.became() == [
        (1, RunCommandStatus.TAKEN),
        (3, RunCommandStatus.TAKEN),
        (2, RunCommandStatus.DROPPED),
        (4, RunCommandStatus.TAKEN),
    ]
    assert result_of(ended).endswith("Go on\n")
    # It was in the middle of a sentence.
    assert any(
        isinstance(e.what, AgentSaid) and e.what.cut_off and e.what.text
        for e in server.events
    )


async def test_being_told_twice_is_as_being_told_once(
    server: Server, tmp_path: Path
) -> None:
    """Whoever does not know whether the worker heard it tells it again."""
    await server.start(command(1, START))
    async with worker(server, tmp_path):
        await server.give(command(1, START))
        await server.turn_ended()
        for _ in range(3):
            await server.give(command(2, SAY, "Make it shorter"))
        ended = await server.turn_ended()
        await server.give(command(2, SAY, "Make it shorter"))
        await server.wait_for(RunWorkerSign)

    assert result_of(ended).count("Make it shorter") == 1
    assert server.became() == [(1, RunCommandStatus.TAKEN), (2, RunCommandStatus.TAKEN)]


async def test_a_question_waits_for_its_answer(server: Server, tmp_path: Path) -> None:
    """The agent then goes on where it was."""
    await server.start(command(1, START), wish="ask a question")
    async with worker(server, tmp_path):
        question = await server.wait_for(AgentQuestion)
        await server.give(command(2, ANSWER, "Green", question.question_id))
        ended = await server.turn_ended()

    assert "It will be this color: Green" in server.said()
    assert ended.outcome.end == AgentTurnEnd.DONE


async def test_it_can_be_stopped_instead_of_answered(
    server: Server, tmp_path: Path
) -> None:
    """Nobody answers then."""
    await server.start(command(1, START), wish="ask a question")
    async with worker(server, tmp_path):
        await server.wait_for(AgentQuestion)
        await server.give(command(2, STOP))
        ended = await server.turn_ended()

    assert ended.outcome.end == AgentTurnEnd.STOPPED


async def test_it_leaves_if_nobody_answers_for_long(
    server: Server, tmp_path: Path
) -> None:
    """Another worker then goes on with the answer, whenever that comes."""
    await server.start(command(1, START), wish="ask a question")
    async with worker(server, tmp_path) as first:
        question = await server.wait_for(AgentQuestion)
        asked = await server.turn_ended()
        await server.wait_for(RunWorkerSign, lambda sign: sign.leaving)
        await asyncio.wait_for(first, 2)
    assert asked.outcome.end == AgentTurnEnd.ASKED

    await server.start(
        command(2, ANSWER, "Green", question.question_id, epoch=2),
        epoch=2,
        session_id=asked.outcome.session_id,
    )
    async with worker(server, tmp_path, epoch=2):
        ended = await server.turn_ended()

    assert server.said()[-2] == "I will go on."
    assert result_of(ended).endswith("\n\nGreen\n")


async def test_it_leaves_when_there_is_nothing_to_do(
    server: Server, tmp_path: Path
) -> None:
    """It says so, and stops by itself."""
    await server.start(command(1, START))
    async with worker(server, tmp_path) as task:
        await server.turn_ended()
        sign = await server.wait_for(RunWorkerSign, lambda sign: sign.leaving)
        await asyncio.wait_for(task, 2)

    assert sign.leaving


async def test_it_does_not_wait_forever_for_what_it_said_to_be_saved(
    server: Server, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """It may be that nobody is there to save it."""
    server.saves = False
    await server.start(command(1, START))
    with caplog.at_level(logging.WARNING):
        async with worker(server, tmp_path) as task:
            await asyncio.wait_for(task, 5)

    assert "Left before all of run 1 was saved" in caplog.text


async def test_a_stop_that_comes_too_late_changes_nothing(
    server: Server, tmp_path: Path
) -> None:
    """The agent was done just before."""
    await server.start(command(1, START))
    async with worker(server, tmp_path):
        await server.turn_ended()
        await server.give(command(2, STOP))
        await server.wait_for(RunCommandChanged)

    assert server.became()[-1] == (2, RunCommandStatus.DROPPED)


async def test_it_only_hears_what_is_for_it(server: Server, tmp_path: Path) -> None:
    """Not what was for the worker before it, or comes too late for that one."""
    await server.start(command(1, START, epoch=1), epoch=1)
    await server.give(command(2, SAY, "For the first one", epoch=1))
    await server.start(command(1, START, epoch=2), epoch=2)
    async with worker(server, tmp_path, epoch=2):
        await server.turn_ended()
        await server.give(command(3, SAY, "For the first one", epoch=1))
        await server.start(epoch=1)
        await server.give(command(4, SAY, "For the second one", epoch=2))
        ended = await server.turn_ended()

    assert "For the first one" not in result_of(ended)
    assert "For the second one" in result_of(ended)
    assert {event.event_id.epoch for event in server.events} == {2}


async def test_reaching_the_limit_ends_the_turn(server: Server, tmp_path: Path) -> None:
    """What came out until then is there."""
    await server.start(command(1, START), wish="something expensive")
    async with worker(server, tmp_path):
        ended = await server.turn_ended()

    assert (ended.outcome.end, ended.outcome.cost_usd) == (AgentTurnEnd.AT_LIMIT, 2.0)
    assert "something expensive" in result_of(ended)


async def test_it_says_if_the_agent_broke(server: Server, tmp_path: Path) -> None:
    """And leaves, as there is nobody to tell anything any more."""
    await server.start(command(1, START), wish="break")
    async with worker(server, tmp_path) as task:
        ended = await server.turn_ended()
        await server.wait_for(RunWorkerSign, lambda sign: sign.leaving)
        await asyncio.wait_for(task, 2)

    assert ended.outcome.end == AgentTurnEnd.FAILED
    assert "broke, as it was told to" in ended.outcome.problem


class OddAgent(Agent, AgentConversation):
    """An agent that does what no agent should."""

    def __init__(self, *, starts: bool) -> None:
        """Constructor."""
        self._starts = starts

    @asynccontextmanager
    async def converse(
        self,
        options: AgentOptions,
        folder: Path,
        *,
        cost_limit_usd: float,
        session_id: str | None,
        ask: AskSomebody,
    ) -> AsyncIterator[AgentConversation]:
        """Have it start, or not."""
        if not self._starts:
            raise Exception("There is no such model")
        yield self

    async def say(self, text: str) -> None:
        """Tell it something, which it does not care about."""

    async def interrupt(self) -> None:
        """It is not doing anything."""

    async def hear(self) -> AsyncIterator[AgentActivity | AgentOutcome]:
        """It leaves without a word about how it went."""
        yield AgentSaid("Goodbye")


@pytest.mark.parametrize(
    ("starts", "first", "problem"),
    [
        (False, RunCommandStatus.DROPPED, "There is no such model"),
        (True, RunCommandStatus.TAKEN, "The agent left"),
    ],
)
async def test_it_says_if_there_is_no_agent(
    server: Server,
    tmp_path: Path,
    starts: bool,
    first: RunCommandStatus,
    problem: str,
) -> None:
    """It gives up on what it was told, or the next worker would try the same again."""
    await server.start(command(1, START), command(2, SAY, "Make it shorter"))
    async with worker(server, tmp_path, agent=OddAgent(starts=starts)):
        ended = await server.turn_ended()

    assert (ended.outcome.end, ended.outcome.problem) == (AgentTurnEnd.FAILED, problem)
    assert sorted(server.became()) == [(1, first), (2, RunCommandStatus.DROPPED)]


async def test_it_says_if_it_cannot_get_at_what_came_out(
    server: Server, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The agent is still there, and can be told to do something about it."""

    async def cannot(*_: object) -> ReviewBookResult:
        raise Exception("It is too large")

    await server.start(command(1, START))
    async with worker(server, tmp_path):
        with monkeypatch.context() as patched:
            patched.setattr(ReviewBookUseCase, "collect", staticmethod(cannot))
            failed = await server.turn_ended()
        await server.give(command(2, SAY, "Make it shorter"))
        ended = await server.turn_ended()

    assert (failed.outcome.end, failed.result) == (AgentTurnEnd.FAILED, None)
    assert failed.outcome.problem == "It is too large"
    assert ended.outcome.end == AgentTurnEnd.DONE


async def test_an_agent_is_told_that_nobody_answers(
    server: Server, tmp_path: Path
) -> None:
    """One that does not stop by itself has to know."""

    class Curious(OddAgent):
        """An agent that asks, and ends its turn when nobody answers."""

        @asynccontextmanager
        async def converse(
            self,
            options: AgentOptions,
            folder: Path,
            *,
            cost_limit_usd: float,
            session_id: str | None,
            ask: AskSomebody,
        ) -> AsyncIterator[AgentConversation]:
            self._ask = ask
            yield self

        async def hear(self) -> AsyncIterator[AgentActivity | AgentOutcome]:
            await asyncio.sleep(0.02)
            try:
                await self._ask(AgentQuestion("1", "Which color?", []))
            except QuestionDroppedError as err:
                yield AgentOutcome(AgentTurnEnd.STOPPED, str(err), 0, None)
            await asyncio.sleep(5)

    await server.start(command(1, START))
    async with worker(server, tmp_path, agent=Curious(starts=True)):
        await server.wait_for(AgentQuestion)
        await server.give(command(2, STOP))
        ended = await server.turn_ended()

    assert ended.outcome.problem == "Nobody is going to answer"


async def test_nothing_is_lost_while_the_bus_is_gone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Also if it comes back with nothing in it."""
    bus = InMemoryRunBus(run_codecs())
    server = Server(bus)
    server.saves = False
    await server.start(command(1, START), wish="slowly")

    async def gone(*_: object) -> None:
        raise RunBusError("Cannot reach it")

    async with worker(server, tmp_path):
        await server.wait_for(AgentToolUse)
        with monkeypatch.context() as patched:
            for name in ("publish", "last_published", "told_worker"):
                patched.setattr(bus, name, gone)
            await asyncio.sleep(0.05)
            await bus.remove(RUN)
        server.events = []
        await server.turn_ended()

    kept = [event for event in server.events if event.is_kept]
    assert kept[0].event_id == RunEventId(1, 1)
    assert server.said()[0] == "I will only pretend to do this."
    assert server.said()[-1] == "It is in PRETEND.md now."


async def test_it_leaves_also_without_a_bus(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Nobody can be told then."""
    bus = InMemoryRunBus(run_codecs())
    server = Server(bus)
    await server.start(command(1, START))

    async def gone(*_: object) -> None:
        raise RunBusError("Cannot reach it")

    with caplog.at_level(logging.WARNING):
        async with worker(server, tmp_path) as task:
            await server.turn_ended()
            monkeypatch.setattr(bus, "publish", gone)
            await asyncio.wait_for(task, 5)

    assert "Could not say goodbye to run 1" in caplog.text


@pytest.mark.parametrize("bus_kind", BUS_KINDS)
async def test_a_run_from_the_use_case_to_what_the_agent_did(
    sample_world: AnySampleWorld, tmp_path: Path, bus_kind: str
) -> None:
    """The parts fit together: somebody asks, a worker dies, and the next one gets it done."""
    async with run_bus("redis" if bus_kind == "redis" else "in-memory") as bus:
        world = SampleRunWorld.on(sample_world, bus)
        run_ref_id = await world.start_review("slowly")
        server = Server(bus, run_ref_id)
        tell_run = TellRunService(world.ports)

        async def status_after_all() -> RunStatus:
            async with sample_world.uow() as uow:
                run = await uow.get(RunRepository).load_locked(run_ref_id)
                for event in server.events:
                    run = run.after(sample_ctx(), event)
                return (await uow.get_for(Run).save(run)).status

        await tell_run.start_worker(sample_ctx(), run_ref_id)
        async with worker(server, tmp_path, epoch=1):
            await server.wait_for(AgentToolUse)
        assert await status_after_all() == RunStatus.WORKING

        await tell_run.start_worker(sample_ctx(), run_ref_id)
        async with worker(
            server, tmp_path, epoch=2, pace=replace(QUICK, between_signs=1)
        ):
            ended = await server.turn_ended()
        assert await status_after_all() == RunStatus.IDLE

    assert result_of(ended).count("Review this: slowly") == 1
