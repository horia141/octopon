"""Use case for starting a quick edit."""

from dataclasses import replace
from pathlib import Path

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.errors import InputValidationError
from jupiter.framework.run.agent.options import AgentOptions
from jupiter.framework.run.agent.outcome import AgentOutcome
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case import mutation_use_case
from jupiter.framework.use_case_io import use_case_args
from octopon.core.apps.public import App, AppRepository, AppStatus, SourceCheckout
from octopon.core.backend_blend import OctoponAgentBackend
from octopon.core.builder.sub.quick_edit.brief import QuickEditBrief
from octopon.core.builder.sub.quick_edit.result import QuickEditResult
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.service.find_open import (
    FindOpenQuickEditService,
)
from octopon.core.builder.sub.quick_edit.stage import QuickEditStage
from octopon.core.builder.sub.quick_edit.text import QuickEditText
from octopon.core.config import (
    OctoponOrganisationAgentUseCase,
    OctoponOrganisationArgs,
    OctoponOrganisationMutationContext,
    OctoponPorts,
)


@use_case_args
class StartQuickEditArgs(OctoponOrganisationArgs):
    """Start quick edit args."""

    app_ref_id: EntityId
    wish: QuickEditText


@mutation_use_case(only_for_globally=OctoponAgentBackend.any_agent())
class StartQuickEditUseCase(
    OctoponOrganisationAgentUseCase[StartQuickEditArgs, QuickEditBrief, QuickEditResult]
):
    """Have an agent change an app, which goes on until a member accepts or discards it."""

    def get_cost_limit_usd(self) -> float:
        """What it may cost before it pauses."""
        return self._global_properties.quick_edit_cost_limit_usd

    async def prepare(
        self,
        uow: DomainUnitOfWork,
        context: OctoponOrganisationMutationContext,
        args: StartQuickEditArgs,
        run_ref_id: EntityId,
    ) -> QuickEditBrief:
        """Make the quick edit, if the app can have one now."""
        await uow.get(AppRepository).lock(args.app_ref_id)
        app = await self._load_in_organisation(uow, App, args.app_ref_id)
        if app.archived:
            raise InputValidationError("Restore the app before you change it")
        if app.status != AppStatus.READY:
            raise InputValidationError("The app is not ready yet")
        if await FindOpenQuickEditService().do_it(uow, app.ref_id) is not None:
            raise InputValidationError(
                "There is an open quick edit of this app already"
            )
        [last_change] = await self._ports.need_app_source().find_changes(
            app.source_key, limit=1
        )
        quick_edit = await uow.get_for(QuickEdit).create(
            QuickEdit.new_quick_edit(
                context.domain_context,
                organisation_ref_id=context.organisation.ref_id,
                app_ref_id=app.ref_id,
                run_ref_id=run_ref_id,
                started_by_user_ref_id=context.user.ref_id,
                wish=args.wish,
                based_on=last_change.id,
            )
        )
        return QuickEditBrief(
            quick_edit_ref_id=quick_edit.ref_id,
            app_name=app.name,
            wish=args.wish,
            branch=quick_edit.branch,
            source=None,
        )

    @staticmethod
    async def equip(ports: OctoponPorts, brief: QuickEditBrief) -> QuickEditBrief:
        """Add the files, as the worker before left them."""
        async with ports.domain_storage_engine.get_unit_of_work() as uow:
            quick_edit = await uow.get_for(QuickEdit).load_by_id(
                brief.quick_edit_ref_id
            )
            app = await uow.get_for(App).load_by_id(quick_edit.app_ref_id)
        source = ports.need_app_source()
        return replace(
            brief, source=await source.pack(app.source_key, quick_edit.branch)
        )

    @staticmethod
    async def set_up(brief: QuickEditBrief, folder: Path) -> None:
        """Make a repository with the files."""
        if brief.source is None:
            raise Exception("There is no app to work on")
        await SourceCheckout.make(folder, brief.source, brief.branch)

    @staticmethod
    def options(brief: QuickEditBrief, folder: Path) -> AgentOptions:
        """How the agent is set up."""
        return AgentOptions(instructions="")

    @staticmethod
    def first_prompt(brief: QuickEditBrief) -> str:
        """What should change, in the words of who asked."""
        return str(brief.wish)

    @staticmethod
    async def collect(
        brief: QuickEditBrief, outcome: AgentOutcome, folder: Path
    ) -> QuickEditResult:
        """All the files as they are now, however the agent ended."""
        return QuickEditResult(work=await SourceCheckout(folder).pack_work())

    @staticmethod
    async def apply(
        ports: OctoponPorts,
        uow: DomainUnitOfWork,
        ctx: DomainContext,
        brief: QuickEditBrief,
        result: QuickEditResult,
    ) -> None:
        """Keep the files on the branch of the quick edit, if that is still open."""
        quick_edit = await uow.get_for(QuickEdit).load_by_id(brief.quick_edit_ref_id)
        if quick_edit.stage != QuickEditStage.OPEN:
            return
        app = await uow.get_for(App).load_by_id(quick_edit.app_ref_id)
        has_changes = await ports.need_app_source().take_over(
            app.source_key, quick_edit.branch, result.work
        )
        await uow.get_for(QuickEdit).save(quick_edit.take_over(ctx, has_changes))
