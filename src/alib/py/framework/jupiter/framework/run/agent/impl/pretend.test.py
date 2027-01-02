"""Tests for an agent that only pretends."""

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

import pytest
from jupiter.framework.run.agent.agent import AgentActivity, AgentConversation
from jupiter.framework.run.agent.impl.pretend import PRETEND_FILE, PretendAgent
from jupiter.framework.run.agent.options import AgentOptions
from jupiter.framework.run.agent.outcome import AgentOutcome
from jupiter.framework.run.agent.plan import AgentPlan
from jupiter.framework.run.agent.question import AgentQuestion
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.agent.tool_use import AgentToolUse
from jupiter.framework.run.agent.turn_end import AgentTurnEnd
from jupiter.framework.run.agent.writing import AgentWriting


async def answer_blue(question: AgentQuestion) -> str:
    """Somebody who always likes blue."""
    return "Blue" if "Blue" in question.choices else "No idea"


@asynccontextmanager
async def conversing(
    folder: Path, memory: str | None = None
) -> AsyncIterator[AgentConversation]:
    """A conversation with one that is quick."""
    async with PretendAgent(pause_seconds=0.001).converse(
        AgentOptions(instructions="None"),
        folder,
        cost_limit_usd=2.0,
        memory=memory,
        ask=answer_blue,
    ) as conversation:
        yield conversation


async def turn(
    conversation: AgentConversation,
) -> tuple[list[AgentActivity], AgentOutcome]:
    """All that it does until it is not working any more, and how that ended."""
    activities: list[AgentActivity] = []
    async for what in conversation.hear():
        if isinstance(what, AgentOutcome):
            return activities, what
        activities.append(what)
    raise AssertionError("It left")


def texts(activities: list[AgentActivity]) -> list[str]:
    """What it said."""
    return [what.text for what in activities if isinstance(what, AgentSaid)]


async def test_it_writes_down_what_it_is_told(tmp_path: Path) -> None:
    """Every time that it is told something."""
    async with conversing(tmp_path) as conversation:
        await conversation.say("Make it blue")
        assert conversation.remember() is None
        activities, outcome = await turn(conversation)
        await conversation.say("Make it red")
        await turn(conversation)

    assert (outcome.end, outcome.cost_usd) == (AgentTurnEnd.DONE, 0.01)
    assert (tmp_path / PRETEND_FILE).read_text() == (
        "# Only pretended\n\nMake it blue\n\nMake it red\n"
    )
    written = "".join(a.text for a in activities if isinstance(a, AgentWriting))
    assert written == "".join(texts(activities))


async def test_it_shows_how_it_gets_there(tmp_path: Path) -> None:
    """With a plan, and with each tool when it starts and when it is over."""
    async with conversing(tmp_path) as conversation:
        await conversation.say("Make it blue")
        activities, _ = await turn(conversation)

    plans = [what for what in activities if isinstance(what, AgentPlan)]
    assert [[step.done for step in plan.steps] for plan in plans] == [
        [False, False],
        [True, False],
    ]
    uses = [what for what in activities if isinstance(what, AgentToolUse)]
    assert [(use.tool_use_id, use.tool, use.output) for use in uses] == [
        ("step-1", "Read", None),
        ("step-1", "Read", "Done"),
        ("step-2", "Write", None),
        ("step-2", "Write", "Done"),
    ]


async def test_it_can_ask(tmp_path: Path) -> None:
    """And goes on with the answer."""
    async with conversing(tmp_path) as conversation:
        await conversation.say("Ask a question")
        activities, _ = await turn(conversation)

    assert "It will be this color: Blue" in texts(activities)


async def test_it_hears_what_it_is_told_while_it_works(tmp_path: Path) -> None:
    """That is no other turn."""
    async with conversing(tmp_path) as conversation:
        await conversation.say("Do it slowly")
        await conversation.say("And make it blue")
        activities, outcome = await turn(conversation)

    assert "I heard this: And make it blue" in texts(activities)
    assert outcome.end == AgentTurnEnd.DONE


async def test_it_can_be_stopped(tmp_path: Path) -> None:
    """And then be told how to go on."""
    async with conversing(tmp_path) as conversation:
        await conversation.interrupt()
        await conversation.say("Do it slowly")
        await asyncio.sleep(0.01)
        await conversation.interrupt()
        _, outcome = await turn(conversation)
        assert outcome.end == AgentTurnEnd.STOPPED

        await conversation.say("Go on")
        _, outcome = await turn(conversation)
        assert outcome.end == AgentTurnEnd.DONE


async def test_it_can_reach_its_limit(tmp_path: Path) -> None:
    """It costs all that it may."""
    async with conversing(tmp_path) as conversation:
        await conversation.say("Do something expensive")
        _, outcome = await turn(conversation)

    assert (outcome.end, outcome.cost_usd) == (AgentTurnEnd.AT_LIMIT, 2.0)


async def test_it_can_break(tmp_path: Path) -> None:
    """Then nobody hears anything from it any more."""
    async with conversing(tmp_path) as conversation:
        await conversation.say("Just break")
        with pytest.raises(Exception, match="as it was told to"):
            await turn(conversation)


async def test_it_goes_on_with_an_earlier_conversation(tmp_path: Path) -> None:
    """It says so."""
    async with conversing(tmp_path) as conversation:
        await conversation.say("Make it blue")
        await turn(conversation)
        memory = conversation.remember()

    async with conversing(tmp_path, memory) as conversation:
        await conversation.say("Make it red")
        activities, _ = await turn(conversation)

    assert texts(activities)[0] == "I will go on."
