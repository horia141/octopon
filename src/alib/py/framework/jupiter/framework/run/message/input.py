"""Something that the server tells a worker."""

from jupiter.framework.run.message.command_given import RunCommandGiven
from jupiter.framework.run.message.events_saved import RunEventsSaved
from jupiter.framework.run.message.worker_start import RunWorkerStart
from jupiter.framework.value import CompositeValue, value


@value
class RunInput(CompositeValue):
    """Something that the server tells a worker."""

    # They are told apart by their kind.
    what: RunWorkerStart | RunCommandGiven | RunEventsSaved
