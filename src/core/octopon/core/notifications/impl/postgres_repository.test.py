"""Tests for keeping which devices get notifications in PostgreSQL."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.storage.repository import (
    RecordAlreadyExistsError,
    RecordNotFoundError,
)
from octopon.core.notifications.device_notification_settings import (
    DeviceNotificationSettings,
    DeviceNotificationSettingsRepository,
)
from octopon.core.notifications.testing.builders import an_address
from octopon.core.testing.world import World
from octopon.core.users.sub.device.testing.builders import (
    ANOTHER_BROWSER,
    a_browser_registering,
    register,
)

_NOBODY = EntityId("999999")


async def test_they_are_kept_by_device(world: World) -> None:
    """Made once, saved, removed."""
    device = await register(world)
    ctx = world.domain_context()
    settings = DeviceNotificationSettings.new_device_notification_settings(
        ctx, device.ref_id, world.user_ref_id, an_address()
    )

    async with world.uow() as uow:
        repository = uow.get(DeviceNotificationSettingsRepository)
        assert await repository.load_by_key_optional(device.ref_id) is None
        with pytest.raises(RecordNotFoundError):
            await repository.save(settings)
        with pytest.raises(RecordNotFoundError):
            await repository.remove(device.ref_id)
        await repository.create(settings)

    async with world.uow() as uow:
        repository = uow.get(DeviceNotificationSettingsRepository)
        assert await repository.load_by_key_optional(device.ref_id) == settings
        changed = settings.switch(ctx, is_on=False).disconnect(ctx)
        await repository.save(changed)
        assert await repository.find_all(device.ref_id) == [changed]
        assert await repository.find_all([device.ref_id, _NOBODY]) == [changed]
        await repository.remove(device.ref_id)
        assert await repository.find_all(device.ref_id) == []


async def test_a_device_has_them_once(world: World) -> None:
    """A second time is refused."""
    device = await register(world)
    settings = DeviceNotificationSettings.new_device_notification_settings(
        world.domain_context(), device.ref_id, world.user_ref_id, an_address()
    )
    async with world.uow() as uow:
        await uow.get(DeviceNotificationSettingsRepository).create(settings)
    with pytest.raises(RecordAlreadyExistsError):
        async with world.uow() as uow:
            await uow.get(DeviceNotificationSettingsRepository).create(settings)


async def test_they_are_found_by_user_and_by_address(world: World) -> None:
    """The same browser can be at one address for two users, for a moment."""
    grace = (await world.admin()).ref_id
    ctx = world.domain_context()
    mine = await register(world)
    my_other = await register(world, a_browser_registering(ANOTHER_BROWSER))
    of_grace = await register(world, as_user=grace)
    new = DeviceNotificationSettings.new_device_notification_settings

    async with world.uow() as uow:
        repository = uow.get(DeviceNotificationSettingsRepository)
        one = await repository.create(
            new(ctx, mine.ref_id, world.user_ref_id, an_address("one"))
        )
        off = await repository.create(
            new(ctx, my_other.ref_id, world.user_ref_id, an_address("two")).disconnect(
                ctx
            )
        )
        theirs = await repository.create(
            new(ctx, of_grace.ref_id, grace, an_address("one"))
        )

        assert await repository.find_all_for_user(world.user_ref_id) == [one, off]
        assert await repository.find_all_for_user(grace) == [theirs]
        assert await repository.find_all_at(an_address("one")) == [one, theirs]
        assert await repository.find_all_at(an_address("two")) == []
