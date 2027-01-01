"""Builders for notifications, and the devices that get them."""

import base64
import json

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.base.timestamp import Timestamp
from octopon.core.common.url_path import UrlPath
from octopon.core.notifications.device_notification_settings import (
    DeviceNotificationSettings,
    DeviceNotificationSettingsRepository,
)
from octopon.core.notifications.notification import Notification
from octopon.core.notifications.push_address import PushAddress
from octopon.core.notifications.use_case.switch_device import (
    SwitchDeviceNotificationsArgs,
    SwitchDeviceNotificationsUseCase,
)
from octopon.core.notifications.use_case.turn_on import (
    TurnOnNotificationsArgs,
    TurnOnNotificationsUseCase,
)
from octopon.core.testing.world import World
from octopon.core.users.sub.device.device_id import DeviceId
from octopon.core.users.sub.device.root import Device
from octopon.core.users.sub.device.testing.builders import (
    A_BROWSER,
    a_browser_registering,
    register,
)

A_BROWSERS_KEY = ec.derive_private_key(20260615, ec.SECP256R1())
A_BROWSERS_SECRET = b"sixteen-bytes-ok"


def a_subscription(
    name: str = "one", *, host: str = "fcm.googleapis.com", **overrides: object
) -> str:
    """What a browser gives when it subscribes, as JSON."""
    return json.dumps(
        {
            "endpoint": f"https://{host}/fcm/send/{name}",
            "expirationTime": None,
            "keys": {
                "p256dh": base64url(
                    A_BROWSERS_KEY.public_key().public_bytes(
                        serialization.Encoding.X962,
                        serialization.PublicFormat.UncompressedPoint,
                    )
                ),
                "auth": base64url(A_BROWSERS_SECRET),
            },
            **overrides,
        }
    )


def an_address(name: str = "one") -> PushAddress:
    """The push address of a browser."""
    return PushAddress.from_client(f"web-push {a_subscription(name)}")


def base64url(raw: bytes) -> str:
    """Bytes as browsers write them."""
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def a_notification(text: str = "Groceries has a list now") -> Notification:
    """One that is good for an hour after the time that tests start at."""
    return Notification(
        title="It is done",
        text=text,
        path=UrlPath("/app"),
        expires_at=Timestamp.from_components(2026, 6, 15, 10, 0),
    )


async def turn_on(
    world: World,
    address: str = "one",
    device_id: DeviceId = A_BROWSER,
    *,
    as_user: EntityId | None = None,
) -> Device:
    """Have a user turn notifications on in a browser of theirs."""
    device = await register(world, a_browser_registering(device_id), as_user=as_user)
    await world.execute(
        TurnOnNotificationsUseCase,
        TurnOnNotificationsArgs(device_id=device_id, push_address=an_address(address)),
        as_user=as_user,
    )
    return device


async def switch(
    world: World, device: Device, *, is_on: bool, as_user: EntityId | None = None
) -> None:
    """Have a user switch the notifications of a device of theirs on or off."""
    await world.execute(
        SwitchDeviceNotificationsUseCase,
        SwitchDeviceNotificationsArgs(device.ref_id, is_on),
        as_user=as_user,
    )


async def settings_of(
    world: World, device: Device
) -> DeviceNotificationSettings | None:
    """Whether a device gets notifications, and where."""
    async with world.uow() as uow:
        return await uow.get(DeviceNotificationSettingsRepository).load_by_key_optional(
            device.ref_id
        )
