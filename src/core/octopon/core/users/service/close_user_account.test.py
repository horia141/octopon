"""Tests for closing the account of a user."""

import asyncio

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from octopon.core.archival_reason import OctoponArchivalReason
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.root import User
from octopon.core.users.service.close_user_account import CloseUserAccountService
from octopon.core.users.sub.device.root import Device
from octopon.core.users.sub.device.testing.builders import register
from octopon.core.users.sub.organisation.root import Organisation
from octopon.core.users.sub.organisation.sub.invite.root import Invite
from octopon.core.users.sub.organisation.sub.invite.use_case.accept import (
    AcceptInviteArgs,
    AcceptInviteUseCase,
)
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.root import Membership
from octopon.core.users.sub.web_ui_settings.root import WebUiSettings

_BOB = EmailAddress("bob@example.com")


async def _close(world: World, user_ref_id: EntityId) -> None:
    async with world.uow() as uow:
        await CloseUserAccountService().do_it(world.domain_context(), uow, user_ref_id)


async def _members(world: World, organisation: EntityId) -> list[EntityId]:
    async with world.uow() as uow:
        memberships = await uow.get_for(Membership).find_all_generic(
            parent_ref_id=organisation
        )
    return [it.user_ref_id for it in memberships]


async def test_their_devices_are_deleted(world: World) -> None:
    """Those of others stay, also where it is the same browser."""
    grace = (await world.grace()).ref_id
    await register(world)
    of_grace = await register(world, as_user=grace)

    await _close(world, world.user_ref_id)

    async with world.uow() as uow:
        left = await uow.get_for(Device).find_all_generic(allow_archived=True)
    assert left == [of_grace]


async def test_what_is_theirs_is_archived(world: World) -> None:
    """With the organisations where nobody else is, and the invites to those."""
    organisation = await world.create_organisation()
    invite = await world.invite(organisation, _BOB)
    async with world.uow() as uow:
        settings = await uow.get_for(WebUiSettings).load_by_parent(world.user_ref_id)

    await _close(world, world.user_ref_id)

    async with world.uow() as uow:
        user = await uow.get_for(User).load_by_id(
            world.user_ref_id, allow_archived=True
        )
        archived = [
            user,
            await uow.get_for(WebUiSettings).load_by_id(
                settings.ref_id, allow_archived=True
            ),
            await uow.get_for(Organisation).load_by_id(
                organisation, allow_archived=True
            ),
            await uow.get_for(Invite).load_by_id(invite.ref_id, allow_archived=True),
        ]
    assert all(it.archived for it in archived)
    assert user.get_archival_reason(OctoponArchivalReason) == OctoponArchivalReason.USER
    assert await _members(world, organisation) == []


@pytest.mark.parametrize("role", list(OrganisationRole))
async def test_they_leave_where_there_is_another_owner(
    world: World, role: OrganisationRole
) -> None:
    """Whether they are an owner there too or not. For the others nothing changes."""
    organisation = await world.create_organisation()
    bob = await world.sign_up(_BOB)
    await world.add_member(organisation, bob, role)

    await _close(world, bob)

    assert await _members(world, organisation) == [world.user_ref_id]


async def test_it_cannot_be_closed_while_others_would_have_no_owner(
    world: World,
) -> None:
    """And then nothing else of it is done either."""
    alone = await world.create_organisation("Looms")
    organisation = await world.create_organisation("Analytical Engines")
    bob = await world.sign_up(_BOB)
    await world.add_member(organisation, bob)

    with pytest.raises(InputValidationError, match="others in Analytical Engines, and"):
        await _close(world, world.user_ref_id)

    assert not (await world.user()).archived
    assert await _members(world, alone) == [world.user_ref_id]
    assert set(await _members(world, organisation)) == {world.user_ref_id, bob}


async def test_two_owners_who_close_at_once_leave_one_of_them(world: World) -> None:
    """The second one finds that there are others, and no other owner."""
    organisation = await world.create_organisation()
    bob = await world.sign_up(_BOB)
    carol = await world.sign_up(EmailAddress("carol@example.com"))
    await world.add_member(organisation, bob, OrganisationRole.OWNER)
    await world.add_member(organisation, carol)

    results = await asyncio.gather(
        _close(world, world.user_ref_id), _close(world, bob), return_exceptions=True
    )

    assert sum(isinstance(it, InputValidationError) for it in results) == 1
    assert len(await _members(world, organisation)) == 2


async def test_somebody_who_joins_at_once_is_never_without_an_owner(
    world: World,
) -> None:
    """Either they come first and it stays open, or the invite is gone."""
    organisation = await world.create_organisation()
    bob = await world.sign_up(_BOB)
    invite = await world.invite(organisation, _BOB)

    results = await asyncio.gather(
        _close(world, world.user_ref_id),
        world.execute(
            AcceptInviteUseCase,
            AcceptInviteArgs(external_id=invite.external_id),
            as_user=bob,
        ),
        return_exceptions=True,
    )

    assert sum(isinstance(it, InputValidationError) for it in results) == 1
    assert len(await _members(world, organisation)) in (0, 2)
