"""The devices of a user, for tests."""

from typing import Final

from jupiter.framework.base.entity_id import EntityId
from octopon.core.app import AppDistribution, AppPlatform, AppShell, AppVersion
from octopon.core.testing.world import World
from octopon.core.users.sub.device.device_id import DeviceId
from octopon.core.users.sub.device.name import DeviceName
from octopon.core.users.sub.device.root import Device
from octopon.core.users.sub.device.use_case.find import (
    FindDevicesArgs,
    FindDevicesUseCase,
)
from octopon.core.users.sub.device.use_case.register import (
    RegisterDeviceArgs,
    RegisterDeviceUseCase,
)

A_BROWSER: Final[DeviceId] = DeviceId("11111111-1111-4111-8111-111111111111")
ANOTHER_BROWSER: Final[DeviceId] = DeviceId("22222222-2222-4222-8222-222222222222")


def a_browser_registering(
    device_id: DeviceId = A_BROWSER,
    default_name: str = "Chrome on Windows",
    app_version: str = "0.1.0",
) -> RegisterDeviceArgs:
    """What the web UI says when it opens in a browser."""
    return RegisterDeviceArgs(
        device_id=device_id,
        default_name=DeviceName(default_name),
        app_shell=AppShell.BROWSER,
        app_platform=AppPlatform.DESKTOP_WINDOWS,
        app_distribution=AppDistribution.WEB,
        app_version=AppVersion(app_version),
    )


async def register(
    world: World,
    args: RegisterDeviceArgs | None = None,
    as_user: EntityId | None = None,
) -> Device:
    """Register a device, with what Chrome on Windows says unless told otherwise."""
    result = await world.execute(
        RegisterDeviceUseCase, args or a_browser_registering(), as_user=as_user
    )
    return result.device


async def devices_of(world: World, as_user: EntityId | None = None) -> list[Device]:
    """The devices in the list of a user."""
    result = await world.execute(FindDevicesUseCase, FindDevicesArgs(), as_user=as_user)
    return result.devices
