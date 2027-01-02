"""Telling a run something."""

import logging
from collections.abc import Mapping
from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.run.bus.bus import RunBusError
from jupiter.framework.run.command import RunCommand
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.command_status import RunCommandStatus
from jupiter.framework.run.message.command_given import RunCommandGiven
from jupiter.framework.run.message.input import RunInput
from jupiter.framework.run.message.worker_start import RunWorkerStart
from jupiter.framework.run.ports import RunPorts
from jupiter.framework.run.run import Run, RunRepository
from jupiter.framework.run.status import RunStatus
from jupiter.framework.storage.repository import DomainUnitOfWork

LOGGER = logging.getLogger(__name__)


class TellRunService:
    """Telling a run something, in two steps.

    The first is part of whatever else the use case saves. The second is for once that is
    saved for sure, as a worker must not get to know of what then did not happen.
    """

    _ports: Final[RunPorts]

    def __init__(self, ports: RunPorts) -> None:
        """Constructor."""
        self._ports = ports

    async def save(
        self,
        uow: DomainUnitOfWork,
        ctx: DomainContext,
        *,
        run_ref_id: EntityId,
        user_ref_id: EntityId,
        kind: RunCommandKind,
        text: str = "",
        question_id: str | None = None,
    ) -> RunCommand:
        """Save what somebody tells a run, unless this is not the time for it."""
        run = await uow.get(RunRepository).load_locked(run_ref_id)
        run = await uow.get_for(Run).save(run.take_command(ctx, kind))
        command = await uow.get_for(RunCommand).create(
            RunCommand.new_run_command(
                ctx,
                run_ref_id=run_ref_id,
                number=run.command_count,
                user_ref_id=user_ref_id,
                kind=kind,
                text=text,
                question_id=question_id,
            )
        )
        if run.has_worker:
            return command
        # There may be no agent to stop, and then this is all that it takes.
        commands = {
            open_one.number: open_one
            for open_one in await uow.get_for(RunCommand).find_all(run_ref_id)
        }
        for changed in do_stops(ctx, commands):
            commands[changed.number] = await uow.get_for(RunCommand).save(changed)
        return commands[command.number]

    async def send(self, run_ref_id: EntityId) -> None:
        """Send the worker all that it has not taken yet, which it can know already.

        If that fails, it is no reason to fail whatever this is part of. It is saved, and
        can be sent at any time.
        """
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            run = await uow.get_for(Run).load_by_id(run_ref_id)
            commands = await _commands_of(uow, run_ref_id)
        # The next worker gets them all when it starts.
        if not run.has_worker:
            return
        run_bus = self._ports.need_run_bus()
        try:
            for command in commands:
                if command.status == RunCommandStatus.WAITING:
                    await run_bus.tell_worker(
                        run_ref_id, RunInput(RunCommandGiven.of(command, run.epoch))
                    )
        except RunBusError:
            LOGGER.warning("Could not tell run %s something", run_ref_id, exc_info=True)

    async def give_to_worker(
        self, ctx: DomainContext, run_ref_id: EntityId, at_most: int
    ) -> RunWorkerStart | None:
        """Have a new worker take over a run, and say what it has to know.

        Not if the run does not need one any more, or if in as many runs as there may be at
        once a worker has something to do.
        """
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            runs = uow.get(RunRepository)
            if await runs.count_at_work() >= at_most:
                return None
            run = await runs.load_locked(run_ref_id)
            if run.has_worker or run.status != RunStatus.QUEUED:
                return None
            if run.brief is None:
                raise Exception(f"Run {run_ref_id} has nothing for an agent")
            brief = run.brief
            run = await uow.get_for(Run).save(run.give_to_worker(ctx))
            commands = await _commands_of(uow, run_ref_id)
        return RunWorkerStart(
            epoch=run.epoch,
            use_case=run.use_case,
            brief=brief,
            # It is not in the database, and only needed for the worker.
            memory=None,
            cost_left_usd=run.cost_left_usd,
            commands=[
                RunCommandGiven.of(command, run.epoch)
                for command in commands
                if command.status.is_open
            ],
        )


def do_stops(
    ctx: DomainContext, commands: Mapping[int, RunCommand]
) -> list[RunCommand]:
    """What becomes of what a run was told if it was told to stop, and has no worker."""
    stops = [
        number
        for number, command in commands.items()
        if command.kind == RunCommandKind.STOP
        and command.status == RunCommandStatus.WAITING
    ]
    return [
        command.became(
            ctx,
            RunCommandStatus.DONE if number in stops else RunCommandStatus.DROPPED,
        )
        for number, command in commands.items()
        if command.status.is_open and stops and number <= max(stops)
    ]


async def _commands_of(uow: DomainUnitOfWork, run_ref_id: EntityId) -> list[RunCommand]:
    """What a run was told, the oldest first."""
    commands = await uow.get_for(RunCommand).find_all(run_ref_id)
    return sorted(commands, key=lambda command: command.number)
