"""Tests for changing what is known about a user."""

from jupiter.framework.update_action import UpdateAction
from octopon.core.common.timezone import Timezone
from octopon.core.testing.world import World
from octopon.core.users.name import UserName
from octopon.core.users.use_case.update import UpdateUserArgs, UpdateUserUseCase


async def test_changes_what_it_is_told_to(world: World) -> None:
    """The rest stays."""
    before = await world.user()

    await world.execute(
        UpdateUserUseCase,
        UpdateUserArgs(
            name=UpdateAction.change_to(UserName("Ada Lovelace")),
            timezone=UpdateAction.do_nothing(),
        ),
    )

    after = await world.user()
    assert after.name == UserName("Ada Lovelace")
    assert after.timezone == before.timezone

    await world.execute(
        UpdateUserUseCase,
        UpdateUserArgs(
            name=UpdateAction.do_nothing(),
            timezone=UpdateAction.change_to(Timezone("Europe/Bucharest")),
        ),
    )
    assert (await world.user()).timezone == Timezone("Europe/Bucharest")
