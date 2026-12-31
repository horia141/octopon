"""Tests for inviting somebody to an organisation."""

import asyncio

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.sub.organisation.sub.invite.note import InviteNote
from octopon.core.users.sub.organisation.sub.invite.root import INVITE_EXPIRES_IN_DAYS
from octopon.core.users.sub.organisation.sub.invite.status import InviteStatus
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.use_case.close_account import (
    CloseAccountArgs,
    CloseAccountUseCase,
)

_BOB = EmailAddress("bob@example.com")
_BOB_IN_CAPITALS = EmailAddress("Bob@Example.com")


async def test_an_owner_invites_somebody(world: World) -> None:
    """Whether they have an account or not, which it does not tell."""
    organisation = await world.create_organisation()

    invite = await world.invite(
        organisation, _BOB, OrganisationRole.OWNER, note="Join us!"
    )

    assert invite.email_address == _BOB
    assert invite.role == OrganisationRole.OWNER
    assert invite.note == InviteNote("Join us!")
    assert invite.status == InviteStatus.PENDING


async def test_a_member_is_not_invited(world: World) -> None:
    """They have what it is for. Being in another organisation does not matter."""
    organisation = await world.create_organisation()
    another = await world.create_organisation("Looms")
    await world.add_member(organisation, await world.sign_up(_BOB))

    with pytest.raises(InputValidationError, match="is a member already"):
        await world.invite(organisation, _BOB_IN_CAPITALS)
    await world.invite(another, _BOB)


async def test_the_address_of_a_closed_account_is_not_invited(world: World) -> None:
    """Nobody could use the invite."""
    organisation = await world.create_organisation()
    bob = await world.sign_up(_BOB)
    await world.execute(CloseAccountUseCase, CloseAccountArgs(), as_user=bob)

    with pytest.raises(InputValidationError, match="account that was closed"):
        await world.invite(organisation, _BOB_IN_CAPITALS)


async def test_an_address_has_one_pending_invite(world: World) -> None:
    """In each organisation, and until it expires."""
    organisation = await world.create_organisation()
    await world.invite(organisation, _BOB)

    with pytest.raises(InputValidationError, match="has a pending invite already"):
        await world.invite(organisation, _BOB_IN_CAPITALS)
    await world.invite(organisation, EmailAddress("carol@example.com"))
    await world.invite(await world.create_organisation("Looms"), _BOB)
    world.time.advance(days=INVITE_EXPIRES_IN_DAYS)
    await world.invite(organisation, _BOB)


async def test_two_owners_who_invite_the_same_person_at_once_make_one_invite(
    world: World,
) -> None:
    """The second hears that there is one."""
    organisation = await world.create_organisation()

    results = await asyncio.gather(
        *(world.invite(organisation, _BOB) for _ in range(4)), return_exceptions=True
    )

    assert sum(isinstance(it, InputValidationError) for it in results) == 3
