"""Tests for what is new in a run."""

from jupiter.framework.realm.realm import WebRealm
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.message.event import RunEvent
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.news import RunNews
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from jupiter.framework.testing.sample_run_world import run_codecs


def test_a_browser_can_read_it() -> None:
    """It can tell the kinds of events apart, and ask for the rest."""
    news = RunNews(
        run=None,
        commands=None,
        events=[RunEvent(RunEventId(1, 2), DEFAULT_TEST_TIME, AgentSaid("Hello"))],
        through=RunEventId(1, 2),
    )

    encoded = run_codecs().get_encoder(RunNews, WebRealm).encode(news)

    assert isinstance(encoded, dict)
    assert encoded["through"] == "1-2"
    (event,) = encoded["events"]  # type: ignore[misc]
    assert event["event_id"] == "1-2"  # type: ignore[index, call-overload]
    assert event["what"]["kind"] == "agent-said"  # type: ignore[index, call-overload]
