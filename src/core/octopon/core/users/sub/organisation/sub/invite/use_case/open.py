"""Use case for opening the link of an invite."""

from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.common.email_address import EmailAddress
from octopon.core.config import (
    OctoponGuestReadonlyContext,
    OctoponGuestReadonlyUseCase,
)
from octopon.core.users.name import UserName
from octopon.core.users.root import User
from octopon.core.users.sub.organisation.name import OrganisationName
from octopon.core.users.sub.organisation.root import Organisation
from octopon.core.users.sub.organisation.sub.invite.external_id import InviteExternalId
from octopon.core.users.sub.organisation.sub.invite.note import InviteNote
from octopon.core.users.sub.organisation.sub.invite.root import InviteRepository
from octopon.core.users.sub.organisation.sub.invite.status import InviteStatus
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole


@use_case_args
class OpenInviteArgs(UseCaseArgsBase):
    """Open invite args."""

    external_id: InviteExternalId


@use_case_result
class OpenInviteResult(UseCaseResultBase):
    """Open invite result."""

    status: InviteStatus
    email_address: EmailAddress
    organisation_name: OrganisationName
    role: OrganisationRole
    note: InviteNote | None
    invited_by_name: UserName
    invited_by_email_address: EmailAddress


class OpenInviteUseCase(OctoponGuestReadonlyUseCase[OpenInviteArgs, OpenInviteResult]):
    """Open the link of an invite, to see who invites to what.

    Whoever got it may have no account yet, so having the link is enough.
    """

    async def _execute(
        self,
        context: OctoponGuestReadonlyContext,
        args: OpenInviteArgs,
    ) -> OpenInviteResult:
        """Execute the command's action."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            invite = await uow.get(InviteRepository).load_by_external_id(
                args.external_id
            )
            # What is closed by now still says who invited to what. An invite to an
            # organisation that is gone was revoked with it.
            organisation = await uow.get_for(Organisation).load_by_id(
                invite.parent_ref_id, allow_archived=True
            )
            invited_by = await uow.get_for(User).load_by_id(
                invite.invited_by_user_ref_id, allow_archived=True
            )
        return OpenInviteResult(
            status=invite.status_at(self._time_provider.get_current_time()),
            email_address=invite.email_address,
            organisation_name=organisation.name,
            role=invite.role,
            note=invite.note,
            invited_by_name=invited_by.name,
            invited_by_email_address=invited_by.email_address,
        )
