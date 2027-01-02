"""Use case for following a quick edit."""

from collections.abc import AsyncGenerator
from contextlib import aclosing

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.command import RunCommand
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.message.event import RunEvent
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.service.follow import FollowRunService
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case import readonly_use_case
from jupiter.framework.use_case_io import (
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.backend_blend import OctoponAgentBackend
from octopon.core.builder.sub.quick_edit.message import QuickEditMessage
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.service.summarise import (
    SummariseQuickEditsService,
)
from octopon.core.builder.sub.quick_edit.summary import QuickEditSummary
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationReadonlyContext,
    OctoponOrganisationStreamingUseCase,
)


@use_case_args
class FollowQuickEditArgs(OctoponOrganisationArgs):
    """Follow quick edit args."""

    ref_id: EntityId
    # The last event that whoever follows has, or nothing for all of them.
    after: RunEventId | None


@use_case_result
class FollowQuickEditResult(UseCaseResultBase):
    """What is new in a quick edit."""

    # How far it is now, and all that members said. Neither is there if that did not change.
    quick_edit: QuickEditSummary | None
    messages: list[QuickEditMessage] | None
    # What the agent said and did, in order.
    events: list[RunEvent]
    # What to ask for the rest with.
    through: RunEventId | None


@readonly_use_case(only_for_globally=OctoponAgentBackend.any_agent())
class FollowQuickEditUseCase(
    OctoponOrganisationStreamingUseCase[FollowQuickEditArgs, FollowQuickEditResult]
):
    """Follow what is said and done in a quick edit, for a minute or until it is over."""

    async def _perform_stream(
        self, context: OctoponOrganisationReadonlyContext, args: FollowQuickEditArgs
    ) -> AsyncGenerator[FollowQuickEditResult, None]:
        """Execute the command's action."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            quick_edit = await self._load_in_organisation(uow, QuickEdit, args.ref_id)
        follow_run = FollowRunService(self._ports, self._realm_codec_registry)
        async with aclosing(
            follow_run.follow(quick_edit.run_ref_id, args.after, context.user.ref_id)
        ) as all_news:
            async for news in all_news:
                summary = messages = None
                if news.commands is not None:
                    async with (
                        self._ports.domain_storage_engine.get_unit_of_work() as uow
                    ):
                        quick_edit = await uow.get_for(QuickEdit).load_by_id(
                            args.ref_id
                        )
                        [summary] = await SummariseQuickEditsService().do_it(
                            uow, [quick_edit]
                        )
                        messages = await self._messages(uow, quick_edit, news.commands)
                yield FollowQuickEditResult(
                    quick_edit=summary,
                    messages=messages,
                    events=news.events,
                    through=news.through,
                )

    def get_place(self, result: FollowQuickEditResult) -> str | None:
        """What to ask for the rest with."""
        return None if result.through is None else str(result.through)

    @staticmethod
    async def _messages(
        uow: DomainUnitOfWork, quick_edit: QuickEdit, commands: list[RunCommand]
    ) -> list[QuickEditMessage]:
        """What members said, which starts with what should change."""
        names = await SummariseQuickEditsService().find_names(
            uow, {command.user_ref_id for command in commands}
        )
        return [
            QuickEditMessage(
                number=command.number,
                said_by=names[command.user_ref_id],
                said_at=command.created_time,
                kind=command.kind,
                text=(
                    str(quick_edit.wish)
                    if command.kind == RunCommandKind.START
                    else command.text
                ),
                question_id=command.question_id,
                status=command.status,
            )
            for command in commands
        ]
