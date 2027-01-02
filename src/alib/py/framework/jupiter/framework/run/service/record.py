"""Saving what happens in a run."""

import json
import logging
from collections.abc import Mapping, Sequence
from itertools import groupby
from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.base.mutation_id import MutationId
from jupiter.framework.context import DomainContext
from jupiter.framework.mutation_inovcation.invocation_record import (
    MutationInvocationRecord,
    MutationInvocationResult,
)
from jupiter.framework.mutation_inovcation.recorder import MutationInvocationRecorder
from jupiter.framework.realm.realm import RealmCodecRegistry
from jupiter.framework.run.agent_use_case import AnyAgentUseCase
from jupiter.framework.run.bus.bus import RunBusError
from jupiter.framework.run.command import RunCommand
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.command_status import RunCommandStatus
from jupiter.framework.run.message.command_changed import RunCommandChanged
from jupiter.framework.run.message.event import RunEvent
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.turn_ended import RunTurnEnded
from jupiter.framework.run.ports import RunPorts
from jupiter.framework.run.run import Run, RunRepository
from jupiter.framework.run.segment import RunSegment, RunSegmentRepository
from jupiter.framework.run.service.tell import do_stops
from jupiter.framework.run.status import RunStatus
from jupiter.framework.storage.repository import DomainUnitOfWork

LOGGER = logging.getLogger(__name__)

# What a run can be told more in, and then has something to do again.
_CAN_GO_ON: Final[tuple[RunStatus, ...]] = (
    RunStatus.IDLE,
    RunStatus.STOPPED,
    RunStatus.FAILED,
    RunStatus.ASKING,
)
# What nothing more happens in until somebody says something, and nobody asked for.
_WAITS_FOR_PEOPLE: Final[tuple[RunStatus, ...]] = (
    RunStatus.ASKING,
    RunStatus.IDLE,
    RunStatus.AT_LIMIT,
    RunStatus.FAILED,
)


def output_key(run_ref_id: EntityId, event_id: RunEventId) -> str:
    """Where all of a long output is."""
    return f"runs/{run_ref_id}/outputs/{event_id}.txt"


def memory_folder(run_ref_id: EntityId) -> str:
    """Where what the agent remembers is."""
    return f"runs/{run_ref_id}/memory"


def memory_key(run_ref_id: EntityId) -> str:
    """Where all that it knows of the conversation is, as of the last turn."""
    return f"{memory_folder(run_ref_id)}/conversation"


class RecordRunService:
    """Saving what happens in a run, and what comes of it.

    Any of it can happen twice, as whoever does it can stop at any moment. So what came out
    is taken over first, and only what is saved in the end counts as done.
    """

    _ports: Final[RunPorts]
    _codecs: Final[RealmCodecRegistry]
    _use_cases: Final[Mapping[str, type[AnyAgentUseCase]]]
    _invocation_recorder: Final[MutationInvocationRecorder]

    def __init__(
        self,
        ports: RunPorts,
        codecs: RealmCodecRegistry,
        use_cases: Mapping[str, type[AnyAgentUseCase]],
        invocation_recorder: MutationInvocationRecorder,
    ) -> None:
        """Constructor."""
        self._ports = ports
        self._codecs = codecs
        self._use_cases = use_cases
        self._invocation_recorder = invocation_recorder

    async def record(
        self, ctx: DomainContext, run_ref_id: EntityId, events: Sequence[RunEvent]
    ) -> Run:
        """Save what the workers of a run said, and say how it is after that."""
        problem = await self._apply_results(ctx, run_ref_id, events)
        segments = await self._save_files(run_ref_id, events)
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            run = await uow.get(RunRepository).load_locked(run_ref_id)
            was = run.status
            last = await uow.get(RunSegmentRepository).find_last(run_ref_id)
            if last is not None and events[0].event_id <= last:
                raise Exception(f"Somebody else saved this of run {run_ref_id} already")
            for segment in segments:
                await uow.get(RunSegmentRepository).add(run_ref_id, segment)
            ended = [
                event.what
                for event in events
                if run.counts(event) and isinstance(event.what, RunTurnEnded)
            ]
            before = await uow.get_for(RunCommand).find_all(run_ref_id)
            commands = {command.number: command for command in before}
            for event in events:
                if run.counts(event):
                    run = run.after(ctx, event)
                    _update_commands(ctx, commands, event)
            if problem is not None:
                run = run.fail(ctx, problem)
            run = await self._save(uow, ctx, run, before, commands)
        for what in ended:
            await self._log_end(ctx, run, problem or what.outcome.problem)
        await self._notify(ctx, was, run)
        return run

    async def lose_worker(
        self,
        ctx: DomainContext,
        run_ref_id: EntityId,
        *,
        on_purpose: bool = False,
        problem: str = "What the agent runs in stopped",
    ) -> Run:
        """Say that the worker of a run is not there any more, and did not say so itself."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            run = await uow.get(RunRepository).load_locked(run_ref_id)
            was = run.status
            before = await uow.get_for(RunCommand).find_all(run_ref_id)
            commands = {command.number: command for command in before}
            # Whoever told it to stop got what they wanted.
            on_purpose = on_purpose or any(
                command.kind == RunCommandKind.STOP and command.status.is_open
                for command in before
            )
            run = run.lose_worker(ctx, on_purpose, problem)
            if run.status == RunStatus.FAILED:
                # The next worker would only fail on it again.
                for command in before:
                    if command.status.is_open:
                        commands[command.number] = command.became(
                            ctx, RunCommandStatus.DROPPED
                        )
            run = await self._save(uow, ctx, run, before, commands)
        await self._notify(ctx, was, run)
        return run

    async def _save(
        self,
        uow: DomainUnitOfWork,
        ctx: DomainContext,
        run: Run,
        before: list[RunCommand],
        commands: dict[int, RunCommand],
    ) -> Run:
        """Save a run with all that it was told, some of which its worker did not hear."""
        if not run.has_worker and (stopped := do_stops(ctx, commands)):
            commands.update({command.number: command for command in stopped})
            if run.is_at_it:
                run = run.stop_without_worker(ctx)
        if run.status in _CAN_GO_ON and any(
            command.status == RunCommandStatus.WAITING
            and command.kind != RunCommandKind.STOP
            # While there is a question, what was said before it still waits.
            and (
                run.status != RunStatus.ASKING or command.kind == RunCommandKind.ANSWER
            )
            for command in commands.values()
        ):
            run = run.wait_for_worker(ctx)
        for command in before:
            if commands[command.number] != command:
                await uow.get_for(RunCommand).save(commands[command.number])
        return await uow.get_for(Run).save(run)

    async def _log_end(self, ctx: DomainContext, run: Run, problem: str) -> None:
        """Say in the log of what was done that the agent is done with what it was told."""
        record = MutationInvocationRecord(
            trace_id=ctx.trace_id,
            mutation_id=MutationId.new(),
            timestamp=ctx.action_timestamp,
            context_str=run.context_str,
            source=ctx.event_source,
            name=run.use_case,
            args={"run_ref_id": str(run.ref_id)},
            result=(
                MutationInvocationResult.FAILURE
                if problem
                else MutationInvocationResult.SUCCESS
            ),
            error_str=problem or None,
        )
        try:
            await self._invocation_recorder.record(record)
        except Exception:
            # It is done all the same.
            LOGGER.exception("Error writing invocation record")

    async def _notify(self, ctx: DomainContext, was: RunStatus, run: Run) -> None:
        """Tell whoever said something last that it is their turn, if they do not see it."""
        if run.status == was or run.status not in _WAITS_FOR_PEOPLE or not run.brief:
            return
        try:
            async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
                commands = await uow.get_for(RunCommand).find_all(run.ref_id)
            last = max(
                (it for it in commands if it.kind != RunCommandKind.STOP),
                key=lambda command: command.number,
            )
            if last.user_ref_id in await self._find_followers(run.ref_id):
                return
            use_case = self._use_cases[run.use_case]
            await use_case.notify(
                self._ports,
                ctx,
                run.brief.unpack(self._codecs, use_case.brief_type()),
                run.status,
                last.user_ref_id,
            )
        except Exception:
            # They see it once they look.
            LOGGER.exception("Could not tell anybody about run %s", run.ref_id)

    async def _find_followers(self, run_ref_id: EntityId) -> set[EntityId]:
        """Who sees what happens in a run, as far as anybody knows."""
        try:
            return await self._ports.need_run_bus().find_followers(run_ref_id)
        except RunBusError:
            LOGGER.warning("Could not find out who follows run %s", run_ref_id)
            return set()

    async def _apply_results(
        self, ctx: DomainContext, run_ref_id: EntityId, events: Sequence[RunEvent]
    ) -> str | None:
        """Take over what came out of the agent, and say what went wrong with that."""
        for event in events:
            if not isinstance(event.what, RunTurnEnded) or event.what.result is None:
                continue
            try:
                async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
                    run = await uow.get(RunRepository).load_locked(run_ref_id)
                    if not run.counts(event) or run.brief is None:
                        continue
                    use_case = self._use_cases[run.use_case]
                    await use_case.apply(
                        self._ports,
                        uow,
                        ctx,
                        run.brief.unpack(self._codecs, use_case.brief_type()),
                        event.what.result.unpack(self._codecs, use_case.result_type()),
                    )
                    # It knows what it did to the files, so they have to be from the same turn.
                    if event.what.memory is not None:
                        await self._ports.need_object_store().save(
                            memory_key(run_ref_id), event.what.memory.encode()
                        )
            except Exception as err:
                LOGGER.exception("Could not take over the result of run %s", run_ref_id)
                return str(err) or repr(err)
        return None

    async def _save_files(
        self, run_ref_id: EntityId, events: Sequence[RunEvent]
    ) -> list[RunSegment]:
        """Save what is kept of this in files, one for each worker."""
        object_store = self._ports.need_object_store()
        segments = []
        for _, of_worker in groupby(
            (event for event in events if event.is_kept),
            key=lambda event: event.event_id.epoch,
        ):
            kept = list(of_worker)
            for event in kept:
                if (output := event.long_output()) is not None:
                    await object_store.save(
                        output_key(run_ref_id, event.event_id), output.encode()
                    )
            first, last = kept[0].event_id, kept[-1].event_id
            segment = RunSegment(
                first=first,
                last=last,
                object_key=f"runs/{run_ref_id}/events/{first}-to-{last}.jsonl",
            )
            lines = [
                json.dumps(self._codecs.db_encode(event.in_short()), default=str)
                for event in kept
            ]
            await object_store.save(segment.object_key, "\n".join(lines).encode())
            segments.append(segment)
        return segments


def _update_commands(
    ctx: DomainContext, commands: dict[int, RunCommand], event: RunEvent
) -> None:
    """What became of what the run was told, after its worker said something."""
    match event.what:
        case RunCommandChanged(number=number, status=status):
            commands[number] = commands[number].became(ctx, status)
        case RunTurnEnded():
            for number, command in commands.items():
                if command.status == RunCommandStatus.TAKEN:
                    commands[number] = command.became(ctx, RunCommandStatus.DONE)
        case _:
            pass
