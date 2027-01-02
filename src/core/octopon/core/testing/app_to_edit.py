"""An app with quick edits, for tests."""

import tempfile
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.object_store.object_store import ObjectNotFoundError
from jupiter.framework.run.agent.outcome import AgentOutcome
from jupiter.framework.run.agent.question import AgentQuestion
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.agent.turn_end import AgentTurnEnd
from jupiter.framework.run.command_status import RunCommandStatus
from jupiter.framework.run.message.command_changed import RunCommandChanged
from jupiter.framework.run.message.event import RunEvent, RunHappening
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.turn_ended import RunTurnEnded
from jupiter.framework.run.message.worker_sign import RunWorkerSign
from jupiter.framework.run.message.worker_start import RunWorkerStart
from jupiter.framework.run.payload import RunPayload
from jupiter.framework.run.service.record import RecordRunService, memory_key
from jupiter.framework.run.service.tell import TellRunService
from octopon.core.apps.public import App
from octopon.core.builder.sub.quick_edit.brief import QuickEditBrief
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.summary import QuickEditSummary
from octopon.core.builder.sub.quick_edit.text import QuickEditText
from octopon.core.builder.sub.quick_edit.use_case.accept import (
    AcceptQuickEditArgs,
    AcceptQuickEditResult,
    AcceptQuickEditUseCase,
)
from octopon.core.builder.sub.quick_edit.use_case.discard import (
    DiscardQuickEditArgs,
    DiscardQuickEditUseCase,
)
from octopon.core.builder.sub.quick_edit.use_case.load import (
    LoadQuickEditArgs,
    LoadQuickEditUseCase,
)
from octopon.core.builder.sub.quick_edit.use_case.load_diff import (
    LoadQuickEditDiffArgs,
    LoadQuickEditDiffUseCase,
)
from octopon.core.builder.sub.quick_edit.use_case.say import (
    SayToQuickEditArgs,
    SayToQuickEditUseCase,
)
from octopon.core.builder.sub.quick_edit.use_case.start import (
    StartQuickEditArgs,
    StartQuickEditUseCase,
)
from octopon.core.testing.world import World, realm_codec_registry


@dataclass(frozen=True)
class AppToEdit:
    """An app that is there to be changed, and what happens with its quick edits."""

    world: World
    organisation: EntityId
    app: EntityId

    @staticmethod
    async def make(world: World) -> "AppToEdit":
        """A new app, in an organisation of the world's user."""
        organisation = await world.create_organisation()
        return AppToEdit(world, organisation, await world.create_app(organisation))

    async def is_remembered(self, ref_id: EntityId) -> bool:
        """Whether its agent could still go on with the conversation."""
        key = memory_key((await self.entity(ref_id)).run_ref_id)
        try:
            await self.world.ports.need_object_store().load(key)
        except ObjectNotFoundError:
            return False
        return True

    async def start(
        self, wish: str = "Make it blue", as_user: EntityId | None = None
    ) -> EntityId:
        """Ask for a change, and give the id of the quick edit."""
        result = await self.world.execute(
            StartQuickEditUseCase,
            StartQuickEditArgs(
                organisation_ref_id=self.organisation,
                app_ref_id=self.app,
                wish=QuickEditText(wish),
            ),
            as_user=as_user,
        )
        async with self.world.uow() as uow:
            [quick_edit] = await uow.get_for(QuickEdit).find_all_generic(
                run_ref_id=[result.run_ref_id]
            )
        return quick_edit.ref_id

    async def entity(self, ref_id: EntityId) -> QuickEdit:
        """A quick edit, as it is saved."""
        async with self.world.uow() as uow:
            return await uow.get_for(QuickEdit).load_by_id(ref_id)

    async def app_entity(self) -> App:
        """The app, as it is saved."""
        async with self.world.uow() as uow:
            return await uow.get_for(App).load_by_id(self.app, allow_archived=True)

    async def load(self, ref_id: EntityId) -> QuickEditSummary:
        """A quick edit, as people see it."""
        result = await self.world.execute(
            LoadQuickEditUseCase,
            LoadQuickEditArgs(organisation_ref_id=self.organisation, ref_id=ref_id),
        )
        return result.quick_edit

    async def changed(self, ref_id: EntityId) -> list[str]:
        """Which files are different in a quick edit."""
        result = await self.world.execute(
            LoadQuickEditDiffUseCase,
            LoadQuickEditDiffArgs(organisation_ref_id=self.organisation, ref_id=ref_id),
        )
        return [str(file.path) for file in result.files]

    async def history(self) -> list[str]:
        """What the app says of each of its changes, the newest first."""
        changes = await self.world.ports.need_app_source().find_changes(
            (await self.app_entity()).source_key, limit=10
        )
        return [change.title for change in changes]

    async def say(self, ref_id: EntityId, text: str = "And red") -> None:
        """Say something in it."""
        await self.world.execute(
            SayToQuickEditUseCase,
            SayToQuickEditArgs(
                organisation_ref_id=self.organisation,
                ref_id=ref_id,
                text=QuickEditText(text),
            ),
        )

    async def accept(self, ref_id: EntityId) -> AcceptQuickEditResult:
        """Accept it."""
        return await self.world.execute(
            AcceptQuickEditUseCase,
            AcceptQuickEditArgs(organisation_ref_id=self.organisation, ref_id=ref_id),
        )

    async def discard(self, ref_id: EntityId) -> None:
        """Discard it."""
        await self.world.execute(
            DiscardQuickEditUseCase,
            DiscardQuickEditArgs(organisation_ref_id=self.organisation, ref_id=ref_id),
        )

    async def begin_work(
        self, ref_id: EntityId, question: str | None = None
    ) -> RunWorkerStart:
        """Have an agent start with what it was told, and ask something if it has to."""
        quick_edit = await self.entity(ref_id)
        ctx = self.world.domain_context()
        start = await TellRunService(self.world.ports).give_to_worker(
            ctx, quick_edit.run_ref_id, 10
        )
        if start is None:
            raise Exception("There is nothing to do for an agent")
        taken: list[RunHappening] = [
            RunCommandChanged(command.number, RunCommandStatus.TAKEN)
            for command in start.commands
        ]
        if question is not None:
            taken.append(AgentQuestion("question-1", question, choices=[]))
        await self._record(quick_edit, start.epoch, 1, *taken)
        return start

    async def end_work(
        self,
        ref_id: EntityId,
        start: RunWorkerStart,
        *,
        end: AgentTurnEnd = AgentTurnEnd.DONE,
        problem: str = "",
        cost_usd: float = 0.5,
        files: Mapping[str, str] | None = None,
    ) -> None:
        """Have the agent end, having written these files, where `a_txt` is `a.txt`."""
        quick_edit = await self.entity(ref_id)
        realms = realm_codec_registry()
        brief = await StartQuickEditUseCase.equip(
            self.world.ports, start.brief.unpack(realms, QuickEditBrief)
        )
        outcome = AgentOutcome(end=end, problem=problem, cost_usd=cost_usd)
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            await StartQuickEditUseCase.set_up(brief, folder)
            for file, text in (files or {}).items():
                (folder / file.replace("_", ".")).write_text(text)
            result = await StartQuickEditUseCase.collect(brief, outcome, folder)
        await self._record(
            quick_edit,
            start.epoch,
            100,
            AgentSaid("It is done"),
            RunTurnEnded(outcome, RunPayload.pack(realms, result), memory="All of it"),
            RunWorkerSign(leaving=True),
        )

    async def work(self, ref_id: EntityId, **files: str) -> None:
        """Have the agent do what it was told, which changes these files."""
        await self.end_work(ref_id, await self.begin_work(ref_id), files=files)

    async def _record(
        self, quick_edit: QuickEdit, epoch: int, first: int, *whats: RunHappening
    ) -> None:
        recorder = RecordRunService(
            self.world.ports,
            realm_codec_registry(),
            {StartQuickEditUseCase.__name__: StartQuickEditUseCase},
            self.world.invocation_recorder,
        )
        await recorder.record(
            self.world.domain_context(),
            quick_edit.run_ref_id,
            [
                RunEvent(
                    RunEventId(epoch, seq), self.world.time.get_current_time(), what
                )
                for seq, what in enumerate(whats, first)
            ],
        )
