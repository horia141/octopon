"""Tests for joining an organisation with an invite."""

import asyncio

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.backend_blend import OctoponEmailVerificationStrategy
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.config import make_global_properties
from octopon.core.testing.world import MakeWorld, World
from octopon.core.users.root import UserEmailNotVerifiedError
from octopon.core.users.sub.organisation.sub.invite.root import INVITE_EXPIRES_IN_DAYS
from octopon.core.users.sub.organisation.sub.invite.use_case.accept import (
    AcceptInviteArgs,
    AcceptInviteUseCase,
)
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.use_case.load import (
    LoadOrganisationArgs,
    LoadOrganisationUseCase,
)

_BOB = EmailAddress("bob@example.com")


async def test_whoever_accepts_is_in_the_organisation(world: World) -> None:
    """With the role that the invite is for, and not a second time."""
    organisation = await world.create_organisation()
    invite = await world.invite(
        organisation, EmailAddress("Bob@Example.com"), OrganisationRole.OWNER
    )
    bob = await world.sign_up(_BOB)
    args = AcceptInviteArgs(external_id=invite.external_id)

    result = await world.execute(AcceptInviteUseCase, args, as_user=bob)

    assert result.organisation_ref_id == organisation
    loaded = await world.execute(
        LoadOrganisationUseCase,
        LoadOrganisationArgs(organisation_ref_id=organisation),
        as_user=bob,
    )
    assert loaded.role == OrganisationRole.OWNER
    with pytest.raises(InputValidationError, match="used already"):
        await world.execute(AcceptInviteUseCase, args, as_user=bob)


async def test_an_invite_is_only_for_its_address(world: World) -> None:
    """Somebody else with the link does not use it up."""
    organisation = await world.create_organisation()
    invite = await world.invite(organisation, _BOB)
    bob = await world.sign_up(_BOB)
    carol = await world.sign_up(EmailAddress("carol@example.com"))
    args = AcceptInviteArgs(external_id=invite.external_id)

    with pytest.raises(InputValidationError, match="another email address"):
        await world.execute(AcceptInviteUseCase, args, as_user=carol)
    await world.execute(AcceptInviteUseCase, args, as_user=bob)


async def test_an_invite_expires(world: World) -> None:
    """After which only a new one helps."""
    invite = await world.invite(await world.create_organisation(), _BOB)
    bob = await world.sign_up(_BOB)
    world.time.advance(days=INVITE_EXPIRES_IN_DAYS)

    with pytest.raises(InputValidationError, match="expired"):
        await world.execute(
            AcceptInviteUseCase,
            AcceptInviteArgs(external_id=invite.external_id),
            as_user=bob,
        )


async def test_an_address_is_verified_before_its_invite_is_used(
    make_world: MakeWorld,
) -> None:
    """The link is no proof, as whoever invited may have sent it anywhere."""
    async with make_world(
        global_properties=make_global_properties(
            email_verification_strategy=OctoponEmailVerificationStrategy.VERIFY
        )
    ) as world:
        invite = await world.invite(await world.create_organisation(), _BOB)
        bob = await world.sign_up(_BOB, verify=False)

        with pytest.raises(UserEmailNotVerifiedError):
            await world.execute(
                AcceptInviteUseCase,
                AcceptInviteArgs(external_id=invite.external_id),
                as_user=bob,
            )


async def test_an_invite_that_is_accepted_twice_at_once_is_used_once(
    world: World,
) -> None:
    """Such as by a double click."""
    invite = await world.invite(await world.create_organisation(), _BOB)
    bob = await world.sign_up(_BOB)
    args = AcceptInviteArgs(external_id=invite.external_id)

    results = await asyncio.gather(
        *(world.execute(AcceptInviteUseCase, args, as_user=bob) for _ in range(3)),
        return_exceptions=True,
    )

    assert sum(isinstance(it, InputValidationError) for it in results) == 2
