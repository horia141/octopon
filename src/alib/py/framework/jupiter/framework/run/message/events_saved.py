"""What a worker said is saved."""

from typing import Literal

from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.value import CompositeValue, value


@value
class RunEventsSaved(CompositeValue):
    """All that a worker said up to here is saved, so it need not remember it any more."""

    through: RunEventId
    kind: Literal["run-events-saved"] = "run-events-saved"
