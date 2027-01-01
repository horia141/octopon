"""Tests for a device that a user uses ThoughtForge on."""

import pytest
from jupiter.framework.base.adate import ADate
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from octopon.core.app import AppDistribution, AppPlatform, AppShell, AppVersion
from octopon.core.testing.config import make_domain_context
from octopon.core.users.sub.device.name import DeviceName
from octopon.core.users.sub.device.root import Device
from octopon.core.users.sub.device.testing.builders import A_BROWSER

_THE_1ST = ADate.from_components(2027, 1, 1)
_THE_2ND = ADate.from_components(2027, 1, 2)


def _new(app_shell: AppShell = AppShell.BROWSER) -> Device:
    return Device.new_device(
        make_domain_context(),
        user_ref_id=EntityId("1"),
        device_id=A_BROWSER,
        default_name=DeviceName("Chrome on Windows"),
        app_shell=app_shell,
        app_platform=AppPlatform.DESKTOP_WINDOWS,
        app_distribution=AppDistribution.WEB,
        app_version=AppVersion("0.1.0"),
        today=_THE_1ST,
    )


def _see_again(device: Device, default_name: str) -> Device:
    return device.see_again(
        make_domain_context(),
        default_name=DeviceName(default_name),
        app_shell=AppShell.BROWSER,
        app_platform=AppPlatform.DESKTOP_LINUX,
        app_distribution=AppDistribution.WEB,
        app_version=AppVersion("0.2.0"),
        today=_THE_2ND,
    )


def test_it_follows_what_the_device_is() -> None:
    """The name too, as long as nobody picked one."""
    device = _see_again(_new(), "Chrome on Linux")

    assert device.name == DeviceName("Chrome on Linux")
    assert device.device_id == A_BROWSER
    assert device.app_platform == AppPlatform.DESKTOP_LINUX
    assert device.app_version == AppVersion("0.2.0")
    assert device.last_seen_on == _THE_2ND


def test_it_keeps_a_name_that_the_user_picked() -> None:
    """Whatever it is by then."""
    device = _new().rename(make_domain_context(), DeviceName("The old laptop"))

    device = _see_again(device, "Chrome on Linux")

    assert device.name == DeviceName("The old laptop")
    assert device.has_chosen_name


@pytest.mark.parametrize(
    "app_shell", [AppShell.DESKTOP_ELECTRON, AppShell.MOBILE_CAPACITOR]
)
def test_our_own_apps_are_devices_too(app_shell: AppShell) -> None:
    """Next to the browsers on the same machine."""
    assert _new(app_shell).app_shell == app_shell


def test_what_calls_the_api_is_not_a_device() -> None:
    """Nobody sits at it."""
    with pytest.raises(InputValidationError, match="api is not a device"):
        _new(AppShell.API)
