"""Tests for what signing up does, whichever way somebody signs in.

What it does for each way is in the tests of the use cases that use it.
"""

import pytest
from octopon.core.common.email_address import EmailAddress
from octopon.core.common.timezone import Timezone
from octopon.core.testing.world import World
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.name import UserName
from octopon.core.users.root import (
    UserAlreadyExistsButIsArchivedError,
    UserAlreadyExistsError,
)
from octopon.core.users.service.sign_up import SignUpService
from octopon.core.users.sub.web_ui_settings.root import WebUiSettings
from octopon.core.users.use_case.close_account import (
    CloseAccountArgs,
    CloseAccountUseCase,
)


async def _create(world: World, email_address: str) -> None:
    async with world.uow() as uow:
        user = await SignUpService(world.ports, world.global_properties).create(
            world.domain_context(),
            uow,
            email_address=EmailAddress(email_address),
            name=UserName("Bob"),
            timezone=Timezone("Europe/London"),
            method=UserAuthMethod.LOCAL,
            is_theirs=False,
        )
        await uow.get_for(WebUiSettings).load_by_parent(user.ref_id)


async def test_an_address_is_for_one_account(world: World) -> None:
    """Which is known by it, in capitals or not. It stays with one that is closed."""
    await _create(world, "bob@example.com")

    with pytest.raises(UserAlreadyExistsError):
        await _create(world, "Bob@example.com")

    await world.execute(CloseAccountUseCase, CloseAccountArgs())
    with pytest.raises(UserAlreadyExistsButIsArchivedError):
        await _create(world, "ada@example.com")
