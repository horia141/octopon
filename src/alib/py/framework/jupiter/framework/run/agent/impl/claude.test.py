"""Tests for Claude, which is the real Claude Code with a model that only pretends."""

import asyncio
import os
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from pathlib import Path
from typing import cast

import pytest
from claude_agent_sdk import ClaudeSDKClient, Message
from jupiter.framework.run.agent.agent import (
    AgentActivity,
    AgentConversation,
    AskSomebody,
    QuestionDroppedError,
)
from jupiter.framework.run.agent.impl import claude
from jupiter.framework.run.agent.impl.claude import ClaudeAgent
from jupiter.framework.run.agent.options import AgentOptions
from jupiter.framework.run.agent.outcome import AgentOutcome
from jupiter.framework.run.agent.plan import AgentPlan
from jupiter.framework.run.agent.plan_step import AgentPlanStep
from jupiter.framework.run.agent.question import AgentQuestion
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.agent.tool_use import AgentToolUse
from jupiter.framework.run.agent.turn_end import AgentTurnEnd
from jupiter.framework.run.agent.writing import AgentWriting
from jupiter.framework.testing.pretend_model import PretendModel, notes, says, uses

COST_USD = 0.012


class Home:
    """Where Claude Code works, and where it keeps its own things."""

    def __init__(self, path: Path) -> None:
        """Constructor."""
        self.folder = path / "app"
        self.folder.mkdir()
        self.settings = path / "settings"

    @asynccontextmanager
    async def conversing(
        self,
        model: PretendModel,
        *,
        memory: str | None = None,
        cost_limit_usd: float = 2.0,
        ask: AskSomebody | None = None,
    ) -> AsyncIterator[AgentConversation]:
        """A conversation with it."""

        async def nobody(_: AgentQuestion) -> str:
            raise AssertionError("It asked something")

        agent = ClaudeAgent(
            "sonnet",
            "FAKEFAKE",
            more_env={
                "ANTHROPIC_BASE_URL": model.url,
                "NO_PROXY": "127.0.0.1",
                "CLAUDE_CONFIG_DIR": str(self.settings),
                "CLAUDE_CODE_MAX_RETRIES": "1",
            },
        )
        async with asyncio.timeout(30):
            async with agent.converse(
                AgentOptions(instructions="Write in plain words."),
                self.folder,
                cost_limit_usd=cost_limit_usd,
                memory=memory,
                ask=ask or nobody,
            ) as conversation:
                yield conversation


@pytest.fixture()
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Home:
    """Where it works, with nothing in it."""
    # These tests can be started by another Claude Code, whose settings are not for this one.
    for name in list(os.environ):
        if name.startswith(("ANTHROPIC_", "CLAUDE")):
            monkeypatch.delenv(name)
    return Home(tmp_path)


async def turn(
    conversation: AgentConversation,
    then: Callable[[AgentActivity], Awaitable[None]] | None = None,
) -> tuple[list[AgentActivity], AgentOutcome]:
    """All that it does until it is not working any more, and how that ended."""
    activities: list[AgentActivity] = []
    async for what in conversation.hear():
        if isinstance(what, AgentOutcome):
            return activities, what
        activities.append(what)
        if then is not None:
            await then(what)
    raise AssertionError("It left")


def without_writing(activities: list[AgentActivity]) -> list[AgentActivity]:
    """All but the words as they come."""
    return [what for what in activities if not isinstance(what, AgentWriting)]


def texts(activities: list[AgentActivity]) -> list[str]:
    """What it said."""
    return [what.text for what in activities if isinstance(what, AgentSaid)]


async def test_others_hear_what_it_says_and_does(home: Home) -> None:
    """In the order that it does."""
    (home.folder / "AGENTS.md").write_text("The app is about ducks.")
    path = str(home.folder / "a.txt")
    with PretendModel(
        [says("I will write it."), uses("Write", "1", file_path=path, content="blue")],
        [notes("It is there."), uses("Bash", "2", command="cat a.txt;\n  exit 3")],
        [notes(""), says("It is blue now.")],
    ) as model:
        async with home.conversing(model) as conversation:
            assert conversation.remember() is None
            await conversation.say("/Make it blue")
            activities, outcome = await turn(conversation)

    assert without_writing(activities) == [
        AgentSaid("I will write it."),
        AgentToolUse("1", "Write", "a.txt", None),
        AgentToolUse(
            "1",
            "Write",
            "a.txt",
            f"File created successfully at: {path} (file state is current in your "
            "context — no need to Read it back)",
        ),
        AgentSaid("It is there."),
        AgentToolUse("2", "Bash", "cat a.txt; exit 3", None),
        AgentToolUse("2", "Bash", "cat a.txt; exit 3", "Exit code 3\nblue", True),
        AgentSaid("It is blue now."),
    ]
    written = "".join(it.text for it in activities if isinstance(it, AgentWriting))
    assert written == "I will write it.It is there.It is blue now."
    assert outcome.end == AgentTurnEnd.DONE
    assert outcome.cost_usd == pytest.approx(3 * COST_USD)
    assert (home.folder / "a.txt").read_text() == "blue"
    for known in ("about ducks", "Write in plain words.", "/Make it blue"):
        assert model.was_told(known)


async def test_it_has_a_plan(home: Home) -> None:
    """Others hear of it each time that it changes."""
    todos = [
        {"content": "Look", "status": "completed", "activeForm": "Looking"},
        {"content": "Write", "status": "in_progress", "activeForm": "Writing"},
        {"content": "Check", "status": "pending", "activeForm": "Checking"},
    ]
    with PretendModel([uses("TodoWrite", "1", todos=todos)], [says("Fine")]) as model:
        async with home.conversing(model) as conversation:
            await conversation.say("Make it blue")
            activities, _ = await turn(conversation)

    assert without_writing(activities) == [
        AgentPlan(
            [
                AgentPlanStep("Look", started=True, done=True),
                AgentPlanStep("Write", started=True, done=False),
                AgentPlanStep("Check", started=False, done=False),
            ]
        ),
        AgentSaid("Fine"),
    ]


async def test_it_asks_questions(home: Home) -> None:
    """One after the other, and not before others heard what it said before that."""
    questions = [
        {
            "question": "Which color?",
            "header": "Color",
            "multiSelect": False,
            "options": [
                {"label": "Red", "description": "As a rose"},
                {"label": "Blue", "description": "As the sea"},
            ],
        },
        {
            "question": "For whom?",
            "header": "Who",
            "multiSelect": True,
            "options": [
                {"label": "Ducks", "description": ""},
                {"label": "Geese", "description": ""},
            ],
        },
    ]
    happened: list[AgentActivity | AgentQuestion] = []

    async def answer(question: AgentQuestion) -> str:
        happened.append(question)
        return f"Answer {question.question_id}"

    async def note(activity: AgentActivity) -> None:
        happened.append(activity)

    with PretendModel(
        [says("Let me ask."), uses("AskUserQuestion", "7", questions=questions)]
    ) as model:
        async with home.conversing(model, ask=answer) as conversation:
            await conversation.say("Make it blue")
            await turn(conversation, note)

    assert [it for it in happened if not isinstance(it, AgentWriting)] == [
        AgentSaid("Let me ask."),
        AgentQuestion(
            "7-1",
            "Which color?\n- Red: As a rose\n- Blue: As the sea",
            ["Red", "Blue"],
        ),
        AgentQuestion(
            "7-2", "For whom?\nIt can be several of these.", ["Ducks", "Geese"]
        ),
        AgentSaid("Done"),
    ]
    assert model.was_told("Answer 7-1")
    assert model.was_told("Answer 7-2")


@pytest.mark.parametrize("with_a_word", [True, False])
async def test_it_can_be_stopped_instead_of_answered(
    home: Home, with_a_word: bool
) -> None:
    """Also if it only hears that there is no answer. It is the same conversation after that."""
    question = {
        "question": "Which color?",
        "header": "Color",
        "multiSelect": False,
        "options": [
            {"label": "Red", "description": ""},
            {"label": "Blue", "description": ""},
        ],
    }
    dropped = asyncio.Event()

    async def drop(_: AgentQuestion) -> str:
        dropped.set()
        if with_a_word:
            await asyncio.sleep(5)
        raise QuestionDroppedError("Nobody is going to answer")

    with PretendModel([uses("AskUserQuestion", "1", questions=[question])]) as model:
        async with home.conversing(model, ask=drop) as conversation:
            await conversation.say("Make it blue")
            hearing = asyncio.create_task(turn(conversation))
            await dropped.wait()
            if with_a_word:
                await conversation.interrupt()
            _, stopped = await hearing
            await conversation.say("Make it red")
            activities, outcome = await turn(conversation)

    assert (stopped.end, outcome.end) == (AgentTurnEnd.STOPPED, AgentTurnEnd.DONE)
    assert texts(activities) == ["Done"]


async def test_it_hears_more_while_it_works(home: Home) -> None:
    """At the next step, in the same turn."""
    with PretendModel([uses("Bash", "1", command="sleep 0.5")]) as model:
        async with home.conversing(model) as conversation:

            async def say_more(what: AgentActivity) -> None:
                if isinstance(what, AgentToolUse) and what.output is None:
                    await conversation.say("Make it large")

            await conversation.say("Make it blue")
            activities, outcome = await turn(conversation, say_more)

    assert texts(activities) == ["Done"]
    assert model.was_told("Make it large")
    assert outcome.cost_usd == pytest.approx(2 * COST_USD)


async def test_what_comes_too_late_for_a_turn_makes_it_longer(home: Home) -> None:
    """Whoever said it waits for one end only."""
    with PretendModel([says("It is blue")], [says("It is large")]) as model:
        async with home.conversing(model) as conversation:

            async def say_more(what: AgentActivity) -> None:
                if what == AgentSaid("It is blue"):
                    await conversation.say("Make it large")

            await conversation.say("Make it blue")
            activities, outcome = await turn(conversation, say_more)

    assert texts(activities) == ["It is blue", "It is large"]
    assert outcome.cost_usd == pytest.approx(2 * COST_USD)


async def test_it_can_be_stopped(home: Home) -> None:
    """With what it was told and did not get to. It knows of that, and does nothing about it."""
    with PretendModel(
        [says("Look."), uses("Bash", "1", command="sleep 20")],
        # It can just have begun with that.
        [says("It is large")],
        seconds_between_words=0.2,
    ) as model:
        async with home.conversing(model) as conversation:

            async def stop(what: AgentActivity) -> None:
                if isinstance(what, AgentToolUse) and what.output is None:
                    await conversation.say("Make it large")
                    await conversation.interrupt()

            await conversation.say("Make it blue")
            activities, stopped = await turn(conversation, stop)
            # There is nothing to stop any more.
            await conversation.interrupt()
            await conversation.say("Go on")
            _, outcome = await turn(conversation)

    assert without_writing(activities) == [
        AgentSaid("Look."),
        AgentToolUse("1", "Bash", "sleep 20", None),
        AgentToolUse("1", "Bash", "sleep 20", "", failed=True),
    ]
    assert (stopped.end, stopped.problem) == (AgentTurnEnd.STOPPED, "")
    assert stopped.cost_usd == pytest.approx(COST_USD)
    assert (outcome.end, outcome.problem) == (AgentTurnEnd.DONE, "")
    assert outcome.cost_usd == pytest.approx(COST_USD)
    assert model.was_told("Make it large")


async def test_it_stops_at_the_limit_of_what_it_may_cost(home: Home) -> None:
    """Once it is over that. It does not know before."""
    with PretendModel([uses("Bash", "1", command="echo 1")]) as model:
        async with home.conversing(model, cost_limit_usd=0.0) as conversation:
            await conversation.say("Make it blue")
            _, outcome = await turn(conversation)

    assert (outcome.end, outcome.problem) == (AgentTurnEnd.AT_LIMIT, "")
    assert outcome.cost_usd == pytest.approx(COST_USD)
    assert len(model.asked) == 1


async def test_it_says_what_went_wrong_with_its_model(home: Home) -> None:
    """That is not something that it said. It can be told to go on, if that helps."""
    with PretendModel(401, 401, [says("It is blue")]) as model:
        async with home.conversing(model) as conversation:
            await conversation.say("Make it blue")
            activities, failed = await turn(conversation)
            await conversation.say("Go on")
            _, outcome = await turn(conversation)

    assert activities == []
    assert failed.end == AgentTurnEnd.FAILED
    assert failed.problem == ("Failed to authenticate. API Error: 401 The model broke")
    assert outcome.end == AgentTurnEnd.DONE


async def test_an_answer_that_is_no_answer_is_a_failure(home: Home) -> None:
    """Such as if its model will not do it."""
    with PretendModel([says("I will not")], stop_reason="refusal") as model:
        async with home.conversing(model) as conversation:
            await conversation.say("Make it blue")
            _, outcome = await turn(conversation)

    assert outcome.end == AgentTurnEnd.FAILED
    assert outcome.problem != ""


async def test_it_goes_on_with_an_earlier_conversation(home: Home) -> None:
    """Also of its helpers, whose words are for it alone. It costs only what is new."""
    with PretendModel(
        [uses("Agent", "1", description="Look", prompt="Look for ducks")],
        [says("I am looking."), uses("Bash", "2", command="echo duck")],
        [says("There is one.")],
        [says("I found one.")],
    ) as model:
        async with home.conversing(model) as conversation:
            await conversation.say("Find a duck")
            activities, _ = await turn(conversation)
            memory = conversation.remember()

    helper = without_writing(activities)
    assert helper[:3] == [
        AgentToolUse("1", "Agent", "Look", None),
        AgentToolUse("2", "Bash", "echo duck", None),
        AgentToolUse("2", "Bash", "echo duck", "duck"),
    ]
    assert isinstance(helper[3], AgentToolUse)
    assert "There is one." in (helper[3].output or "")
    assert texts(activities) == ["I found one."]

    assert memory is not None
    with PretendModel() as model:
        async with home.conversing(model, memory=memory) as conversation:
            await conversation.say("And another one")
            _, outcome = await turn(conversation)
            longer = conversation.remember()

    for known in ("Find a duck", "I found one.", "And another one"):
        assert model.was_told(known)
    assert outcome.cost_usd == pytest.approx(COST_USD)
    assert longer is not None
    assert len(longer) > len(memory)


async def test_too_much_is_not_remembered(
    home: Home, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """It would be in the way of everything else."""
    monkeypatch.setattr(claude, "_LARGEST_MEMORY", 10)
    with PretendModel() as model:
        async with home.conversing(model) as conversation:
            await conversation.say("Make it blue")
            await turn(conversation)
            assert conversation.remember() is None

    assert "too long to remember" in caplog.text


async def test_it_can_be_gone(home: Home) -> None:
    """Such as if the machine has no memory left."""
    with PretendModel([uses("Bash", "1", command="kill -9 $PPID")]) as model:
        async with home.conversing(model) as conversation:
            await conversation.say("Make it blue")
            with pytest.raises(Exception, match="exit code"):
                await turn(conversation)


def a_conversation() -> claude._ClaudeConversation:
    """One that did not start yet."""
    return claude._ClaudeConversation(
        Path("/app"), claude._Transcript(None), lambda _: asyncio.sleep(0, "")
    )


async def test_it_can_leave() -> None:
    """Without saying why."""

    class Client:
        """It has nothing to say."""

        async def receive_messages(self) -> AsyncIterator[Message]:
            """Nothing."""
            nothing: list[Message] = []
            for message in nothing:
                yield message

    conversation = a_conversation()
    conversation.start(cast(ClaudeSDKClient, Client()))

    assert [what async for what in conversation.hear()] == []


def test_what_a_tool_is_used_on_fits_in_a_line() -> None:
    """Not all of a long command does."""
    conversation = a_conversation()

    assert conversation._about({"command": "cd /app/src && ls\n/app/"}) == (
        "cd src && ls"
    )
    assert conversation._about({"command": "a" * 300}) == "a" * 199 + "…"
    assert conversation._about({}) == ""
