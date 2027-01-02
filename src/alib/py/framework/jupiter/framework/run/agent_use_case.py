"""A use case that an agent works for."""

import abc
import types
from pathlib import Path
from typing import Any, Generic, TypeVar, get_args

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.component_properties import ComponentProperties
from jupiter.framework.context import DomainContext
from jupiter.framework.global_properties import GlobalProperties
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.run.agent.options import AgentOptions
from jupiter.framework.run.agent.outcome import AgentOutcome
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.payload import RunPayload
from jupiter.framework.run.ports import RunPorts
from jupiter.framework.run.run import Run
from jupiter.framework.run.service.tell import TellRunService
from jupiter.framework.run.status import RunStatus
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case import (
    LoggedInMutationContext,
    LoggedInMutationUseCase,
    LoggedInSession,
)
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_result,
)
from jupiter.framework.utils.classes_defined_in import classes_defined_in
from jupiter.framework.utils.utils import find_all_modules
from jupiter.framework.value import CompositeValue

_PortsT = TypeVar("_PortsT", bound=RunPorts)
_GlobalPropertiesT = TypeVar("_GlobalPropertiesT", bound=GlobalProperties)
_ComponentPropertiesT = TypeVar("_ComponentPropertiesT", bound=ComponentProperties)
_LoggedInSessionT = TypeVar("_LoggedInSessionT", bound=LoggedInSession)
_LoggedInMutationContextT = TypeVar(
    "_LoggedInMutationContextT", bound=LoggedInMutationContext
)
_UseCaseArgsT = TypeVar("_UseCaseArgsT", bound=UseCaseArgsBase)
_BriefT = TypeVar("_BriefT", bound=CompositeValue)
_ResultT = TypeVar("_ResultT", bound=CompositeValue)


@use_case_result
class RunStartedResult(UseCaseResultBase):
    """What there is to say of the work of an agent when it was only asked for."""

    run_ref_id: EntityId


class AgentUseCase(
    LoggedInMutationUseCase[
        _PortsT,
        _GlobalPropertiesT,
        _ComponentPropertiesT,
        _LoggedInSessionT,
        _LoggedInMutationContextT,
        _UseCaseArgsT,
        RunStartedResult,
    ],
    abc.ABC,
    Generic[
        _PortsT,
        _GlobalPropertiesT,
        _ComponentPropertiesT,
        _LoggedInSessionT,
        _LoggedInMutationContextT,
        _UseCaseArgsT,
        _BriefT,
        _ResultT,
    ],
):
    """A command that an agent works for, which can take minutes or days.

    Executing it only starts a run, and a worker does the rest. So its parts run in different
    places. The server executes it, which is `prepare`. The others are static, as the
    programs that they run in do not execute it: `equip`, `apply` and `notify` are where
    the runs are looked after, and the rest next to the agent, without any of the ports.
    """

    async def _perform_mutation(
        self,
        progress_reporter: ProgressReporter,
        context: _LoggedInMutationContextT,
        args: _UseCaseArgsT,
    ) -> RunStartedResult:
        """Start a run."""
        ctx = context.domain_context
        tell_run = TellRunService(self._ports)
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            run = await uow.get_for(Run).create(
                Run.new_run(ctx, self.__class__.__name__, self.get_cost_limit_usd())
            )
            brief = await self.prepare(uow, context, args, run.ref_id)
            await uow.get_for(Run).save(
                run.start_from(ctx, RunPayload.pack(self._realm_codec_registry, brief))
            )
            await tell_run.save(
                uow,
                ctx,
                run_ref_id=run.ref_id,
                user_ref_id=context.auth_token.user_ref_id,
                kind=RunCommandKind.START,
            )
        return RunStartedResult(run_ref_id=run.ref_id)

    @classmethod
    def brief_type(cls) -> type[CompositeValue]:
        """The type of what the agent gets."""
        return cls._payload_types()[0]

    @classmethod
    def result_type(cls) -> type[CompositeValue]:
        """The type of what comes out."""
        return cls._payload_types()[1]

    @classmethod
    def _payload_types(cls) -> list[type[CompositeValue]]:
        """The brief and the result, from the base that it was declared with."""
        (base,) = cls.__orig_bases__  # type: ignore[attr-defined]
        return [
            arg
            for arg in get_args(base)
            if isinstance(arg, type) and issubclass(arg, CompositeValue)
        ]

    @abc.abstractmethod
    def get_cost_limit_usd(self) -> float:
        """What a run may cost before it pauses."""

    @abc.abstractmethod
    async def prepare(
        self,
        uow: DomainUnitOfWork,
        context: _LoggedInMutationContextT,
        args: _UseCaseArgsT,
        run_ref_id: EntityId,
    ) -> _BriefT:
        """Check that this can be done, and work out what the agent gets."""

    @staticmethod
    async def equip(ports: _PortsT, brief: _BriefT) -> _BriefT:
        """The brief as a worker gets it, each time that one starts.

        It can have what is too much to keep with the run, or what changes while it goes on,
        such as the files to work on.
        """
        return brief

    @staticmethod
    async def set_up(brief: _BriefT, folder: Path) -> None:
        """Put what the agent works on in its folder. This runs next to the agent."""

    @staticmethod
    @abc.abstractmethod
    def options(brief: _BriefT, folder: Path) -> AgentOptions:
        """How the agent is set up. This runs next to the agent."""

    @staticmethod
    @abc.abstractmethod
    def first_prompt(brief: _BriefT) -> str:
        """What the agent is told first. This runs next to the agent."""

    @staticmethod
    @abc.abstractmethod
    async def collect(brief: _BriefT, outcome: AgentOutcome, folder: Path) -> _ResultT:
        """What came out, each time that the agent is not working any more.

        This runs next to the agent.
        """

    @staticmethod
    @abc.abstractmethod
    async def apply(
        ports: _PortsT,
        uow: DomainUnitOfWork,
        ctx: DomainContext,
        brief: _BriefT,
        result: _ResultT,
    ) -> None:
        """Take over what came out, in a transaction of its own.

        The same can come twice, and then the second time must change nothing.
        """

    @staticmethod
    async def notify(
        ports: _PortsT,
        ctx: DomainContext,
        brief: _BriefT,
        status: RunStatus,
        user_ref_id: EntityId,
    ) -> None:
        """Tell a user that the agent is done, asks something, or cannot go on.

        It is the one who said something last, and only if they do not follow the run at the
        moment. This is outside of any transaction, and nobody tries again if it fails.
        """


# One of them, whatever it is about. What runs next to an agent is the same for all.
AnyAgentUseCase = AgentUseCase[Any, Any, Any, Any, Any, Any, Any, Any]  # type: ignore[explicit-any]


def find_agent_use_cases(
    *module_roots: types.ModuleType,
) -> dict[str, type[AnyAgentUseCase]]:
    """All of them that there are in some modules, by the name that their runs have."""
    found: dict[str, type[AnyAgentUseCase]] = {}
    for module in find_all_modules(*module_roots):
        use_case: type[AnyAgentUseCase]
        for use_case in classes_defined_in(module, AgentUseCase):
            found[use_case.__name__] = use_case
    return found
