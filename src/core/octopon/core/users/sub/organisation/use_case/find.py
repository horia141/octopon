"""Use case for finding the organisations that somebody is in."""

from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
    use_case_result_part,
)
from octopon.core.config import (
    OctoponLoggedInReadonlyContext,
    OctoponTransactionalLoggedInReadOnlyUseCase,
)
from octopon.core.users.sub.organisation.root import Organisation
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.root import Membership


@use_case_args
class FindOrganisationsArgs(UseCaseArgsBase):
    """Find organisations args."""


@use_case_result_part
class FindOrganisationsResultEntry(UseCaseResultBase):
    """One of the organisations, and what whoever asks may do there."""

    organisation: Organisation
    role: OrganisationRole


@use_case_result
class FindOrganisationsResult(UseCaseResultBase):
    """Find organisations result."""

    # By name.
    entries: list[FindOrganisationsResultEntry]


class FindOrganisationsUseCase(
    OctoponTransactionalLoggedInReadOnlyUseCase[
        FindOrganisationsArgs, FindOrganisationsResult
    ]
):
    """Find the organisations that whoever asks is in."""

    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponLoggedInReadonlyContext,
        args: FindOrganisationsArgs,
    ) -> FindOrganisationsResult:
        """Execute the command's action."""
        memberships = await uow.get_for(Membership).find_all_generic(
            user_ref_id=[context.user.ref_id]
        )
        roles = {
            membership.organisation.ref_id: membership.role
            for membership in memberships
        }
        organisations = await uow.get_for(Organisation).find_all(filter_ref_ids=roles)
        return FindOrganisationsResult(
            entries=[
                FindOrganisationsResultEntry(
                    organisation=organisation, role=roles[organisation.ref_id]
                )
                for organisation in sorted(
                    organisations,
                    # Two can have the same name.
                    key=lambda o: (str(o.name).casefold(), o.ref_id.as_int()),
                )
            ]
        )
