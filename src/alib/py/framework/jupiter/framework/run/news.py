"""What is new in a run."""

from jupiter.framework.run.command import RunCommand
from jupiter.framework.run.message.event import RunEvent
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.summary import RunSummary
from jupiter.framework.use_case_io import UseCaseResultBase, use_case_result


@use_case_result
class RunNews(UseCaseResultBase):
    """What is new in a run, since what whoever follows it knows of already."""

    # How far it is now, and all that people told it. Neither is there if that did not change.
    run: RunSummary | None
    commands: list[RunCommand] | None
    # What the agent said and did, in order.
    events: list[RunEvent]
    # What to ask for the rest with.
    through: RunEventId | None
