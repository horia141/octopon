"""Tests for changing the properties of an organisation."""

import asyncio

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.storage.repository import EntityNotFoundError
from jupiter.framework.update_action import UpdateAction
from octopon.core.archival_reason import OctoponArchivalReason
from octopon.core.testing.config import make_domain_context
from octopon.core.testing.world import World
from octopon.core.users.sub.organisation.name import OrganisationName
from octopon.core.users.sub.organisation.root import (
    Organisation,
    OrganisationRepository,
)
from octopon.core.users.sub.organisation.use_case.update import (
    UpdateOrganisationArgs,
    UpdateOrganisationUseCase,
)


async def _organisation(world: World, ref_id: EntityId) -> Organisation:
    async with world.uow() as uow:
        return await uow.get_for(Organisation).load_by_id(ref_id, allow_archived=True)


async def test_changes_the_name_of_that_one(world: World) -> None:
    """And of no other. Without a new name it keeps the one it has."""
    looms = await world.create_organisation("Looms")
    organisation = await world.create_organisation("Analytical Engines")

    for name in (
        UpdateAction.change_to(OrganisationName("Difference Engines")),
        UpdateAction[OrganisationName].do_nothing(),
    ):
        await world.execute(
            UpdateOrganisationUseCase,
            UpdateOrganisationArgs(organisation_ref_id=organisation, name=name),
        )

        renamed = await _organisation(world, organisation)
        assert renamed.name == OrganisationName("Difference Engines")
    assert (await _organisation(world, looms)).name == OrganisationName("Looms")


async def test_does_not_bring_back_one_that_is_closed_at_once(world: World) -> None:
    """It waits for that, and then there is no organisation to change."""
    ref_id = await world.create_organisation()

    async with world.uow() as uow:
        await uow.get(OrganisationRepository).lock(ref_id)
        update = asyncio.create_task(
            world.execute(
                UpdateOrganisationUseCase,
                UpdateOrganisationArgs(
                    organisation_ref_id=ref_id,
                    name=UpdateAction.change_to(OrganisationName("Looms")),
                ),
            )
        )
        # Long enough for it to get to where it waits.
        await asyncio.sleep(0.2)
        organisation = await uow.get_for(Organisation).load_by_id(ref_id)
        await uow.get_for(Organisation).save(
            organisation.mark_archived(
                make_domain_context(), OctoponArchivalReason.USER
            )
        )

    with pytest.raises(EntityNotFoundError):
        await update
    assert (await _organisation(world, ref_id)).archived
