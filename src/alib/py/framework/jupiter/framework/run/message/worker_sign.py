"""Whether the worker of a run is there."""

from typing import Literal

from jupiter.framework.value import CompositeValue, value


@value
class RunWorkerSign(CompositeValue):
    """The worker of a run is still there, or is about to leave.

    It leaves when there was nothing to do for a while. The next thing that the run is told
    takes another worker.
    """

    leaving: bool
    kind: Literal["run-worker-sign"] = "run-worker-sign"
