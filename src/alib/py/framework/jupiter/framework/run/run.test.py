"""Tests for the work of an agent."""

from dataclasses import replace

import pytest
from jupiter.framework.errors import InputValidationError
from jupiter.framework.run.agent.outcome import AgentOutcome
from jupiter.framework.run.agent.question import AgentQuestion
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.agent.turn_end import AgentTurnEnd
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.command_status import RunCommandStatus
from jupiter.framework.run.message.command_changed import RunCommandChanged
from jupiter.framework.run.message.event import RunEvent, RunHappening
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.turn_ended import RunTurnEnded
from jupiter.framework.run.message.worker_sign import RunWorkerSign
from jupiter.framework.run.payload import RunPayload
from jupiter.framework.run.run import Run
from jupiter.framework.run.status import RunStatus
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from jupiter.framework.testing.sample_context import sample_ctx

START, SAY, ANSWER, STOP = RunCommandKind
TAKEN = RunCommandChanged(1, RunCommandStatus.TAKEN)


def a_run(status: RunStatus = RunStatus.QUEUED, epoch: int = 1) -> Run:
    """A run that is that far, with its first worker."""
    return replace(
        Run.new_run(sample_ctx(), "ReviewBookUseCase", cost_limit_usd=2.0),
        status=status,
        epoch=epoch,
        has_worker=True,
    )


def said(what: RunHappening, epoch: int = 1) -> RunEvent:
    """Something that the worker said."""
    return RunEvent(RunEventId(epoch, 1), DEFAULT_TEST_TIME, what)


def ended(end: AgentTurnEnd, session_id: str | None = None) -> RunEvent:
    """The worker said that the agent is not working any more."""
    return said(RunTurnEnded(AgentOutcome(end, "", 0.5, session_id), None))


def test_a_new_one_waits_for_its_first_worker() -> None:
    """What the agent gets comes a moment later."""
    run = Run.new_run(sample_ctx(), "ReviewBookUseCase", cost_limit_usd=2.0)
    assert (run.status, run.epoch, run.brief) == (RunStatus.QUEUED, 0, None)

    run = run.start_from(sample_ctx(), RunPayload("{}")).give_to_worker(sample_ctx())

    assert (run.epoch, run.brief) == (1, RunPayload("{}"))


@pytest.mark.parametrize(
    ("status", "kind", "after"),
    [
        (RunStatus.QUEUED, START, RunStatus.QUEUED),
        (RunStatus.QUEUED, SAY, RunStatus.QUEUED),
        (RunStatus.WORKING, SAY, RunStatus.WORKING),
        (RunStatus.IDLE, SAY, RunStatus.QUEUED),
        (RunStatus.STOPPED, SAY, RunStatus.QUEUED),
        (RunStatus.FAILED, SAY, RunStatus.QUEUED),
        (RunStatus.ASKING, ANSWER, RunStatus.QUEUED),
        # It is stopped once the agent did, which its worker says.
        (RunStatus.QUEUED, STOP, RunStatus.QUEUED),
        (RunStatus.WORKING, STOP, RunStatus.WORKING),
        (RunStatus.ASKING, STOP, RunStatus.ASKING),
    ],
)
def test_it_can_be_told_what_there_is_a_time_for(
    status: RunStatus, kind: RunCommandKind, after: RunStatus
) -> None:
    """Each of them counts."""
    run = a_run(status).take_command(sample_ctx(), kind)

    assert (run.status, run.command_count) == (after, 1)


@pytest.mark.parametrize(
    ("status", "kind", "problem"),
    [
        (RunStatus.ENDED, SAY, "This is over"),
        (RunStatus.ENDED, STOP, "This is over"),
        (RunStatus.IDLE, STOP, "nothing to stop"),
        (RunStatus.WORKING, ANSWER, "no question"),
        (RunStatus.ASKING, SAY, "a question to answer first"),
        (RunStatus.AT_LIMIT, SAY, "reached the limit"),
    ],
)
def test_it_cannot_be_told_anything_at_any_time(
    status: RunStatus, kind: RunCommandKind, problem: str
) -> None:
    """Who tries is told why not."""
    with pytest.raises(InputValidationError, match=problem):
        a_run(status).take_command(sample_ctx(), kind)


def test_its_worker_says_how_far_it_is() -> None:
    """It works once the agent knows of something, and then may ask."""
    run = a_run().after(sample_ctx(), said(TAKEN))
    assert run.status == RunStatus.WORKING

    run = run.after(sample_ctx(), said(AgentSaid("Hello")))
    assert run.status == RunStatus.WORKING

    run = run.after(sample_ctx(), said(AgentQuestion("1", "Which color?", [])))
    assert run.status == RunStatus.ASKING


def test_what_an_agent_never_gets_to_changes_nothing() -> None:
    """The run is as it was."""
    dropped = said(RunCommandChanged(1, RunCommandStatus.DROPPED))

    assert a_run(RunStatus.IDLE).after(sample_ctx(), dropped).status == RunStatus.IDLE


@pytest.mark.parametrize(
    ("end", "after"),
    [
        (AgentTurnEnd.DONE, RunStatus.IDLE),
        (AgentTurnEnd.STOPPED, RunStatus.STOPPED),
        (AgentTurnEnd.ASKED, RunStatus.ASKING),
        (AgentTurnEnd.AT_LIMIT, RunStatus.AT_LIMIT),
        (AgentTurnEnd.FAILED, RunStatus.FAILED),
    ],
)
def test_it_is_as_the_turn_ended(end: AgentTurnEnd, after: RunStatus) -> None:
    """For each way in which one can."""
    run = a_run(RunStatus.WORKING).after(sample_ctx(), ended(end))

    assert run.status == after


def test_the_costs_of_its_turns_add_up() -> None:
    """It can go over the limit a bit, and then has nothing left."""
    run = a_run(RunStatus.WORKING)
    for _ in range(3):
        run = run.after(sample_ctx(), ended(AgentTurnEnd.DONE))
    assert (run.cost_usd, run.cost_left_usd) == (1.5, 0.5)

    for _ in range(2):
        run = run.after(sample_ctx(), ended(AgentTurnEnd.DONE))
    assert (run.cost_usd, run.cost_left_usd) == (2.5, 0.0)


def test_a_turn_that_broke_does_not_lose_the_conversation() -> None:
    """The next worker goes on with the one of the turn before."""
    run = a_run(RunStatus.WORKING).after(
        sample_ctx(), ended(AgentTurnEnd.DONE, session_id="a-session")
    )
    run = run.after(sample_ctx(), ended(AgentTurnEnd.FAILED))

    assert run.session_id == "a-session"


def test_what_an_earlier_worker_says_does_not_count() -> None:
    """Another one took over."""
    run = a_run(epoch=2)

    assert run.after(sample_ctx(), said(TAKEN, epoch=1)) == run


def test_nothing_happens_once_it_is_over() -> None:
    """Its worker may not know yet."""
    run = a_run(RunStatus.WORKING).end(sample_ctx())
    assert run.status == RunStatus.ENDED

    assert run.after(sample_ctx(), said(TAKEN)) == run


@pytest.mark.parametrize(
    "status", [RunStatus.QUEUED, RunStatus.WORKING, RunStatus.ASKING]
)
def test_it_stops_at_once_where_there_is_no_agent(status: RunStatus) -> None:
    """So nobody waits for one."""
    run = replace(a_run(status), has_worker=False)

    assert run.take_command(sample_ctx(), STOP).status == RunStatus.STOPPED


def test_its_worker_says_goodbye() -> None:
    """How far the run is stays the same."""
    run = a_run(RunStatus.IDLE).after(sample_ctx(), said(RunWorkerSign(leaving=True)))

    assert (run.has_worker, run.status) == (False, RunStatus.IDLE)


def test_the_next_worker_does_again_what_a_lost_one_was_at() -> None:
    """Only once, as the one after that would be lost too."""
    run = a_run(RunStatus.WORKING).lose_worker(
        sample_ctx(), on_purpose=False, problem="It broke"
    )
    assert (run.has_worker, run.status) == (False, RunStatus.QUEUED)

    run = run.give_to_worker(sample_ctx()).lose_worker(
        sample_ctx(), on_purpose=False, problem="It broke"
    )
    assert (run.has_worker, run.status) == (False, RunStatus.FAILED)
    assert run.problem == "It broke"


def test_what_a_worker_finished_makes_up_for_one_that_was_lost() -> None:
    """Then it was no more than an accident."""
    run = a_run(RunStatus.WORKING).lose_worker(
        sample_ctx(), on_purpose=False, problem="It broke"
    )
    run = run.give_to_worker(sample_ctx())

    run = run.after(
        sample_ctx(),
        RunEvent(RunEventId(2, 1), DEFAULT_TEST_TIME, ended(AgentTurnEnd.DONE).what),
    )

    assert run.lost_worker_count == 0


def test_stopping_workers_on_purpose_is_no_problem() -> None:
    """However often."""
    run = a_run(RunStatus.WORKING)
    for _ in range(3):
        run = run.lose_worker(sample_ctx(), on_purpose=True, problem="It broke")
        assert run.status == RunStatus.QUEUED
        run = run.give_to_worker(sample_ctx())


def test_a_worker_with_nothing_to_do_can_go() -> None:
    """Nothing is lost with it."""
    run = a_run(RunStatus.IDLE).lose_worker(
        sample_ctx(), on_purpose=False, problem="It broke"
    )

    assert (run.has_worker, run.status) == (False, RunStatus.IDLE)


def test_something_else_can_go_wrong() -> None:
    """But not after it is over."""
    run = a_run(RunStatus.IDLE).fail(sample_ctx(), "No such book")
    assert (run.status, run.problem) == (RunStatus.FAILED, "No such book")

    run = run.take_command(sample_ctx(), RunCommandKind.SAY)
    assert (run.status, run.problem) == (RunStatus.QUEUED, None)

    over = a_run().end(sample_ctx())
    assert over.fail(sample_ctx(), "No such book") == over


def test_it_can_cost_more_if_it_reached_its_limit() -> None:
    """It may have gone over that, so it is what it did cost that counts."""
    run = a_run(RunStatus.AT_LIMIT)
    run = replace(run, cost_usd=2.3)

    run = run.let_cost_more(sample_ctx(), 2.0)

    assert (run.status, run.cost_left_usd) == (RunStatus.STOPPED, 2.0)
    assert run.take_command(sample_ctx(), RunCommandKind.SAY).status == RunStatus.QUEUED
    with pytest.raises(InputValidationError, match="did not reach its limit"):
        run.let_cost_more(sample_ctx(), 2.0)
