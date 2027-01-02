"""Tests for saving what happens in a run."""

import logging
from pathlib import Path
from unittest.mock import AsyncMock

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.mutation_inovcation.invocation_record import (
    MutationInvocationResult,
)
from jupiter.framework.run.agent.outcome import AgentOutcome
from jupiter.framework.run.agent.question import AgentQuestion
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.agent.tool_use import AgentToolUse
from jupiter.framework.run.agent.turn_end import AgentTurnEnd
from jupiter.framework.run.agent.writing import AgentWriting
from jupiter.framework.run.bus.bus import RunBusError
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.command_status import RunCommandStatus
from jupiter.framework.run.message.command_changed import RunCommandChanged
from jupiter.framework.run.message.event import RunEvent, RunHappening
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.turn_ended import RunTurnEnded
from jupiter.framework.run.message.worker_sign import RunWorkerSign
from jupiter.framework.run.payload import RunPayload
from jupiter.framework.run.ports import RunPorts
from jupiter.framework.run.run import Run
from jupiter.framework.run.segment import RunSegment, RunSegmentRepository
from jupiter.framework.run.service.record import memory_key, output_key
from jupiter.framework.run.service.tell import TellRunService
from jupiter.framework.run.status import RunStatus
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from jupiter.framework.testing.sample.book import Book
from jupiter.framework.testing.sample_context import sample_ctx
from jupiter.framework.testing.sample_run_world import (
    ReviewBookBrief,
    ReviewBookResult,
    ReviewBookUseCase,
    SampleRunWorld,
    run_bus,
    run_codecs,
)
from jupiter.framework.testing.sample_world import AnySampleWorld

_, SAY, ANSWER, STOP = RunCommandKind
WAITING, TAKEN, DROPPED, DONE = (
    RunCommandStatus.WAITING,
    RunCommandStatus.TAKEN,
    RunCommandStatus.DROPPED,
    RunCommandStatus.DONE,
)
START_TAKEN = RunCommandChanged(1, TAKEN)


@pytest.fixture()
async def world(sample_world: AnySampleWorld, tmp_path: Path) -> SampleRunWorld:
    """The sample domain, with runs."""
    async with run_bus("in-memory") as bus:
        return SampleRunWorld.on(sample_world, bus, tmp_path)


@pytest.fixture()
async def run_ref_id(world: SampleRunWorld) -> EntityId:
    """A run with its first worker."""
    run_ref_id = await world.start_review("be kind")
    await new_worker(world, run_ref_id)
    return run_ref_id


async def new_worker(world: SampleRunWorld, run_ref_id: EntityId) -> None:
    """Give the run to a worker."""
    tell_run = TellRunService(world.ports)
    assert await tell_run.give_to_worker(sample_ctx(), run_ref_id, at_most=10)


def events(*whats: RunHappening, epoch: int = 1, first: int = 1) -> list[RunEvent]:
    """What a worker said, one after the other."""
    return [
        RunEvent(RunEventId(epoch, seq), DEFAULT_TEST_TIME, what)
        for seq, what in enumerate(whats, first)
    ]


def ended(
    text: str = "Good",
    end: AgentTurnEnd = AgentTurnEnd.DONE,
    memory: str | None = None,
) -> RunTurnEnded:
    """The agent is done, and wrote this."""
    return RunTurnEnded(
        AgentOutcome(end, "", 0.5),
        RunPayload.pack(run_codecs(), ReviewBookResult(text)),
        memory,
    )


async def book_name(world: SampleRunWorld, run_ref_id: EntityId) -> str:
    """The name of the book that the run is about."""
    brief = (await world.load_run(run_ref_id)).brief
    assert brief is not None
    book_ref_id = brief.unpack(run_codecs(), ReviewBookBrief).book_ref_id
    async with world.sample.uow() as uow:
        return str((await uow.get_for(Book).load_by_id(book_ref_id)).name)


async def segments_of(world: SampleRunWorld, run_ref_id: EntityId) -> list[RunSegment]:
    """The files of a run."""
    async with world.sample.uow() as uow:
        return await uow.get(RunSegmentRepository).find_after(run_ref_id, None)


async def test_what_is_kept_goes_in_a_file(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """One event on each line. What is only for those who watch is not in there."""
    await world.record_run().record(
        sample_ctx(),
        run_ref_id,
        events(AgentWriting("Hel"), AgentSaid("Hello"), AgentWriting("B"), ended()),
    )

    (segment,) = await segments_of(world, run_ref_id)
    assert (segment.first, segment.last) == (RunEventId(1, 2), RunEventId(1, 4))
    content = await world.ports.need_object_store().load(segment.object_key)
    said, done = content.decode().split("\n")
    assert '"Hello"' in said
    assert '"run-turn-ended"' in done


async def test_a_long_output_gets_a_file_of_its_own(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """The event has only the start of it."""
    output = "long\n" * 4000
    await world.record_run().record(
        sample_ctx(), run_ref_id, events(AgentToolUse("1", "Bash", "ls", output))
    )

    object_store = world.ports.need_object_store()
    (segment,) = await segments_of(world, run_ref_id)
    assert len(await object_store.load(segment.object_key)) < len(output)
    saved = await object_store.load(output_key(run_ref_id, RunEventId(1, 1)))
    assert saved.decode() == output


async def test_the_run_is_as_far_as_its_worker_says(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """With what it was told, what it costs, and what came out of it."""
    recorder = world.record_run()

    run = await recorder.record(sample_ctx(), run_ref_id, events(START_TAKEN))
    assert run.status == RunStatus.WORKING
    assert [c.status for c in await world.load_commands(run_ref_id)] == [TAKEN]
    assert await book_name(world, run_ref_id) == "Dune"

    run = await recorder.record(sample_ctx(), run_ref_id, events(ended(), first=2))
    assert (run.status, run.cost_usd) == (RunStatus.IDLE, 0.5)
    assert await world.load_run(run_ref_id) == run
    assert [c.status for c in await world.load_commands(run_ref_id)] == [DONE]
    assert await book_name(world, run_ref_id) == "be kind"


async def test_what_the_agent_remembers_is_kept(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """That of the last turn whose result was taken over, as it goes with the files of that."""
    recorder = world.record_run()
    for at, what in enumerate(
        [ended(memory="1"), ended(memory="2"), ended("Nonsense", memory="3"), ended()],
        1,
    ):
        await recorder.record(sample_ctx(), run_ref_id, events(what, first=at))

    memory = await world.ports.need_object_store().load(memory_key(run_ref_id))
    assert memory == b"2"


async def test_the_log_has_when_it_was_asked_for_and_when_it_was_done(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """Both for who asked."""
    await world.record_run().record(sample_ctx(), run_ref_id, events(ended()))

    asked, done = world.invocations.records
    assert asked.name == done.name == "ReviewBookUseCase"
    assert asked.context_str == done.context_str == "reader:7"
    assert done.args == {"run_ref_id": str(run_ref_id)}
    assert (done.result, done.error_str) == (MutationInvocationResult.SUCCESS, None)


async def test_it_is_done_also_if_the_log_cannot_be_written(
    world: SampleRunWorld,
    run_ref_id: EntityId,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Doing it again would not help."""

    async def full(_: object) -> None:
        raise OSError("No space left")

    monkeypatch.setattr(world.invocations, "record", full)

    run = await world.record_run().record(
        sample_ctx(), run_ref_id, events(START_TAKEN, ended())
    )

    assert run.status == RunStatus.IDLE
    assert "Error writing invocation record" in caplog.text


async def test_a_result_that_cannot_be_taken_over_fails_the_run(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """Who asked sees why, and can say more. What happened is saved all the same."""
    run = await world.record_run().record(
        sample_ctx(), run_ref_id, events(START_TAKEN, ended("Nonsense"))
    )

    assert (run.status, run.problem) == (RunStatus.FAILED, "The review makes no sense")
    assert len(await segments_of(world, run_ref_id)) == 1
    assert await book_name(world, run_ref_id) == "Dune"
    done = world.invocations.records[-1]
    assert (done.result, done.error_str) == (
        MutationInvocationResult.FAILURE,
        "The review makes no sense",
    )


async def test_nothing_is_taken_over_if_there_is_no_result(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """The agent broke."""
    what = RunTurnEnded(AgentOutcome.failed("It broke"), None, None)

    run = await world.record_run().record(
        sample_ctx(), run_ref_id, events(START_TAKEN, what)
    )

    assert (run.status, run.problem) == (RunStatus.FAILED, "It broke")
    assert await book_name(world, run_ref_id) == "Dune"


async def test_nothing_is_taken_over_from_a_worker_that_was_replaced(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """What it said stays there to see, in a file of its own."""
    recorder = world.record_run()
    await recorder.lose_worker(sample_ctx(), run_ref_id)
    await new_worker(world, run_ref_id)

    run = await recorder.record(
        sample_ctx(),
        run_ref_id,
        events(ended()) + events(START_TAKEN, epoch=2),
    )

    assert (run.status, run.cost_usd) == (RunStatus.WORKING, 0.0)
    assert await book_name(world, run_ref_id) == "Dune"
    assert [s.first for s in await segments_of(world, run_ref_id)] == [
        RunEventId(1, 1),
        RunEventId(2, 1),
    ]


async def test_nothing_is_saved_twice(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """Somebody else looks after the run now, and this one does not know yet."""
    recorder = world.record_run()
    await recorder.record(sample_ctx(), run_ref_id, events(ended()))

    with pytest.raises(Exception, match="Somebody else saved this"):
        await recorder.record(
            sample_ctx(), run_ref_id, events(ended(), AgentSaid("Hello"))
        )

    assert (await world.load_run(run_ref_id)).cost_usd == 0.5


async def test_what_is_said_while_the_worker_leaves_is_for_the_next_one(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """It waits for one then."""
    recorder = world.record_run()
    await recorder.record(sample_ctx(), run_ref_id, events(ended()))
    await world.tell(run_ref_id, SAY, "One more thing")

    run = await recorder.record(
        sample_ctx(), run_ref_id, events(RunWorkerSign(leaving=True), first=2)
    )

    assert (run.has_worker, run.status) == (False, RunStatus.QUEUED)


async def test_what_is_said_while_the_agent_is_almost_done_still_counts(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """The run is not over for who said it."""
    await world.record_run().record(sample_ctx(), run_ref_id, events(START_TAKEN))
    await world.tell(run_ref_id, SAY, "One more thing")

    run = await world.record_run().record(
        sample_ctx(), run_ref_id, events(ended(), first=2)
    )

    assert run.status == RunStatus.QUEUED
    assert [c.status for c in await world.load_commands(run_ref_id)] == [DONE, WAITING]


async def test_a_question_waits_for_its_answer(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """What was said before it does not count as one."""
    recorder = world.record_run()
    await world.tell(run_ref_id, SAY, "One more thing")
    run = await recorder.record(
        sample_ctx(), run_ref_id, events(AgentQuestion("question-0", "Which?", []))
    )
    assert run.status == RunStatus.ASKING

    await world.tell(run_ref_id, ANSWER, "Red")
    run = await recorder.record(
        sample_ctx(),
        run_ref_id,
        events(ended(end=AgentTurnEnd.ASKED), RunWorkerSign(leaving=True), first=2),
    )

    assert (run.has_worker, run.status) == (False, RunStatus.QUEUED)


async def test_a_stop_that_the_worker_did_not_hear_stops_the_run(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """And what was said before it. What was said after it gets a new worker."""
    await world.record_run().record(sample_ctx(), run_ref_id, events(START_TAKEN))
    await world.tell(run_ref_id, STOP)

    run = await world.record_run().lose_worker(sample_ctx(), run_ref_id)

    assert (run.has_worker, run.status) == (False, RunStatus.STOPPED)
    assert [c.status for c in await world.load_commands(run_ref_id)] == [DROPPED, DONE]


async def test_a_stop_that_the_agent_does_not_get_to_stops_the_run(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """The worker knew of it, and went away. It is stopped, however often that happened."""
    await world.record_run().record(sample_ctx(), run_ref_id, events(START_TAKEN))
    await world.record_run().lose_worker(sample_ctx(), run_ref_id)
    await new_worker(world, run_ref_id)
    await world.tell(run_ref_id, STOP)
    taken = RunEvent(
        RunEventId(2, 1),
        DEFAULT_TEST_TIME,
        RunCommandChanged(number=2, status=RunCommandStatus.TAKEN),
    )
    await world.record_run().record(sample_ctx(), run_ref_id, [taken])

    run = await world.record_run().lose_worker(sample_ctx(), run_ref_id)

    assert (run.has_worker, run.status) == (False, RunStatus.STOPPED)
    assert [c.status for c in await world.load_commands(run_ref_id)] == [DROPPED, DONE]


async def test_what_is_said_after_such_a_stop_is_for_the_next_worker(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """Somebody changed their mind."""
    await world.tell(run_ref_id, STOP)
    await world.tell(run_ref_id, SAY, "Do it like this")

    run = await world.record_run().lose_worker(sample_ctx(), run_ref_id)

    assert run.status == RunStatus.QUEUED
    assert [c.status for c in await world.load_commands(run_ref_id)] == [
        DROPPED,
        DONE,
        WAITING,
    ]


async def test_a_stop_changes_nothing_if_the_agent_was_done_before_it(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """The run is as the agent left it."""
    await world.tell(run_ref_id, STOP)

    run = await world.record_run().record(
        sample_ctx(), run_ref_id, events(ended(), RunWorkerSign(leaving=True))
    )

    assert run.status == RunStatus.IDLE


async def test_a_run_whose_workers_get_lost_fails_for_good(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """Nobody tries again what never worked, until somebody says something."""
    recorder = world.record_run()
    run = await recorder.lose_worker(sample_ctx(), run_ref_id)
    assert run.status == RunStatus.QUEUED
    await new_worker(world, run_ref_id)
    stopped = await world.tell(run_ref_id, SAY, "Never mind")
    async with world.sample.uow() as uow:
        await uow.get_for(type(stopped)).save(stopped.became(sample_ctx(), DONE))

    run = await recorder.lose_worker(sample_ctx(), run_ref_id)

    assert (run.has_worker, run.status) == (False, RunStatus.FAILED)
    assert [c.status for c in await world.load_commands(run_ref_id)] == [DROPPED, DONE]
    await world.tell(run_ref_id, SAY, "Try again")
    assert (await world.load_run(run_ref_id)).status == RunStatus.QUEUED


async def test_what_a_run_says_after_it_is_over_is_only_saved(
    world: SampleRunWorld, run_ref_id: EntityId, caplog: pytest.LogCaptureFixture
) -> None:
    """Its worker may not know yet."""
    async with world.sample.uow() as uow:
        run = await uow.get_for(Run).load_by_id(run_ref_id)
        await uow.get_for(Run).save(run.end(sample_ctx()))

    with caplog.at_level(logging.WARNING):
        run = await world.record_run().record(sample_ctx(), run_ref_id, events(ended()))

    assert (run.status, run.cost_usd) == (RunStatus.ENDED, 0.0)
    assert len(await segments_of(world, run_ref_id)) == 1
    assert caplog.text == ""


@pytest.fixture()
def notified(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, RunStatus, EntityId]]:
    """Who was told what of which wish."""
    told: list[tuple[str, RunStatus, EntityId]] = []

    async def notify(
        ports: RunPorts,
        ctx: DomainContext,
        brief: ReviewBookBrief,
        status: RunStatus,
        user_ref_id: EntityId,
    ) -> None:
        told.append((brief.wish, status, user_ref_id))

    monkeypatch.setattr(ReviewBookUseCase, "notify", staticmethod(notify))
    return told


@pytest.mark.parametrize(
    ("what", "status"),
    [
        (ended(), RunStatus.IDLE),
        (ended("Nonsense"), RunStatus.FAILED),
        (ended(end=AgentTurnEnd.FAILED), RunStatus.FAILED),
        (ended(end=AgentTurnEnd.AT_LIMIT), RunStatus.AT_LIMIT),
        (AgentQuestion("1", "Which one?", []), RunStatus.ASKING),
    ],
)
async def test_whoever_started_it_is_told_that_it_waits(
    world: SampleRunWorld,
    run_ref_id: EntityId,
    notified: list[tuple[str, RunStatus, EntityId]],
    what: RunHappening,
    status: RunStatus,
) -> None:
    """Once, also if the worker says more after that."""
    record = world.record_run().record
    await record(sample_ctx(), run_ref_id, events(START_TAKEN))
    assert notified == []

    await record(sample_ctx(), run_ref_id, events(what, first=2))
    await record(sample_ctx(), run_ref_id, events(AgentSaid("Bye"), first=3))

    assert notified == [("be kind", status, EntityId("7"))]


async def test_whoever_said_something_last_is_told(
    world: SampleRunWorld,
    run_ref_id: EntityId,
    notified: list[tuple[str, RunStatus, EntityId]],
) -> None:
    """And nobody of what is not the end yet."""
    record = world.record_run().record
    await record(sample_ctx(), run_ref_id, events(START_TAKEN))
    await world.tell(run_ref_id, SAY, "And short")

    await record(sample_ctx(), run_ref_id, events(ended(), first=2))
    assert (await world.load_run(run_ref_id)).status == RunStatus.QUEUED
    assert notified == []

    await record(
        sample_ctx(),
        run_ref_id,
        events(RunCommandChanged(2, TAKEN), ended(), first=3),
    )
    assert notified == [("be kind", RunStatus.IDLE, EntityId("8"))]


async def test_nobody_is_told_of_what_they_stopped(
    world: SampleRunWorld,
    run_ref_id: EntityId,
    notified: list[tuple[str, RunStatus, EntityId]],
) -> None:
    """That was not them saying something, if it ends by itself all the same."""
    record = world.record_run().record
    await record(sample_ctx(), run_ref_id, events(START_TAKEN))
    await world.tell(run_ref_id, STOP)
    await record(
        sample_ctx(), run_ref_id, events(ended(end=AgentTurnEnd.STOPPED), first=2)
    )
    assert notified == []

    other = await world.start_review("be brief")
    await new_worker(world, other)
    await world.tell(other, STOP)
    await record(sample_ctx(), other, events(START_TAKEN, ended()))
    assert notified == [("be brief", RunStatus.IDLE, EntityId("7"))]


async def test_who_follows_it_is_not_told(
    world: SampleRunWorld,
    run_ref_id: EntityId,
    notified: list[tuple[str, RunStatus, EntityId]],
) -> None:
    """They see it. That somebody else does is no reason."""
    await world.bus.note_follower(run_ref_id, EntityId("7"), "a", 60)
    await world.record_run().record(
        sample_ctx(), run_ref_id, events(START_TAKEN, ended())
    )
    assert notified == []

    other = await world.start_review("be brief")
    await new_worker(world, other)
    await world.bus.note_follower(other, EntityId("8"), "b", 60)
    await world.record_run().record(sample_ctx(), other, events(START_TAKEN, ended()))
    assert notified == [("be brief", RunStatus.IDLE, EntityId("7"))]


async def test_it_is_told_rather_twice_than_not(
    world: SampleRunWorld,
    run_ref_id: EntityId,
    notified: list[tuple[str, RunStatus, EntityId]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When nobody can say who follows."""
    monkeypatch.setattr(
        world.bus, "find_followers", AsyncMock(side_effect=RunBusError("Gone"))
    )

    await world.record_run().record(
        sample_ctx(), run_ref_id, events(START_TAKEN, ended())
    )

    assert len(notified) == 1


async def test_a_run_that_lost_too_many_workers_is_told_of(
    world: SampleRunWorld,
    run_ref_id: EntityId,
    notified: list[tuple[str, RunStatus, EntityId]],
) -> None:
    """And not of the first one, as it goes on by itself."""
    await world.record_run().lose_worker(sample_ctx(), run_ref_id)
    assert notified == []

    await new_worker(world, run_ref_id)
    await world.record_run().lose_worker(sample_ctx(), run_ref_id)
    assert notified == [("be kind", RunStatus.FAILED, EntityId("7"))]


async def test_what_was_done_stays_if_nobody_can_be_told(
    world: SampleRunWorld,
    run_ref_id: EntityId,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """They see it once they look."""
    monkeypatch.setattr(
        ReviewBookUseCase, "notify", AsyncMock(side_effect=OSError("No way out"))
    )

    run = await world.record_run().record(
        sample_ctx(), run_ref_id, events(START_TAKEN, ended())
    )

    assert run.status == RunStatus.IDLE
    assert f"Could not tell anybody about run {run_ref_id}" in caplog.text
