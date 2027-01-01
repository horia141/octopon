"""Tests for a user."""

import pendulum
import pytest
from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from jupiter.framework.update_action import UpdateAction
from octopon.core.common.email_address import EmailAddress
from octopon.core.common.timezone import Timezone
from octopon.core.testing.config import make_domain_context
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.name import UserName
from octopon.core.users.role import UserRole
from octopon.core.users.root import User


def test_a_user_starts_with_what_they_signed_up_with() -> None:
    """At the time that they did."""
    user = User.new_user(
        make_domain_context(),
        email_address=EmailAddress("ada@example.com"),
        name=UserName("Ada"),
        timezone=Timezone("Europe/London"),
        role=UserRole.STANDARD,
        verified=False,
        auth_sign_up_method=UserAuthMethod.LOCAL,
    )

    assert user.email_address == EmailAddress("ada@example.com")
    assert user.name == UserName("Ada")
    assert user.timezone == Timezone("Europe/London")
    assert user.created_time == DEFAULT_TEST_TIME
    assert not user.verified


def test_a_user_can_verify_their_address() -> None:
    """Which changes nothing else about them."""
    ctx = make_domain_context()
    user = User.new_user(
        ctx,
        email_address=EmailAddress("ada@example.com"),
        name=UserName("Ada"),
        timezone=Timezone("Europe/London"),
        role=UserRole.STANDARD,
        verified=False,
        auth_sign_up_method=UserAuthMethod.LOCAL,
    )

    verified = user.mark_verified(ctx)

    assert verified.verified
    assert verified.email_address == user.email_address


def test_a_user_can_change_their_name_and_timezone() -> None:
    """One without the other."""
    ctx = make_domain_context()
    user = User.new_user(
        ctx,
        email_address=EmailAddress("ada@example.com"),
        name=UserName("Ada"),
        timezone=Timezone("Europe/London"),
        role=UserRole.STANDARD,
        verified=True,
        auth_sign_up_method=UserAuthMethod.LOCAL,
    )

    renamed = user.update(
        ctx,
        name=UpdateAction.change_to(UserName("Ada Lovelace")),
        timezone=UpdateAction.do_nothing(),
    )

    assert renamed.name == UserName("Ada Lovelace")
    assert renamed.timezone == user.timezone


def test_a_user_can_become_an_admin() -> None:
    """Which changes nothing else about them."""
    ctx = make_domain_context()
    user = User.new_user(
        ctx,
        email_address=EmailAddress("ada@example.com"),
        name=UserName("Ada"),
        timezone=Timezone("Europe/London"),
        role=UserRole.STANDARD,
        verified=True,
        auth_sign_up_method=UserAuthMethod.LOCAL,
    )

    admin = user.promote_to_admin(ctx)

    assert admin.role == UserRole.ADMIN
    assert admin.name == user.name


def test_google_has_a_say_in_their_address_only_if_it_knows_that_it_is_theirs() -> None:
    """Otherwise they could take over an invite of somebody else. The name is theirs to choose."""
    ctx = make_domain_context()
    user = User.new_user(
        ctx,
        email_address=EmailAddress("ada@example.com"),
        name=UserName("Ada"),
        timezone=Timezone("Europe/London"),
        role=UserRole.STANDARD,
        verified=False,
        auth_sign_up_method=UserAuthMethod.GOOGLE,
    )
    name, address = UserName("Ada King"), EmailAddress("king@example.com")

    unsure = user.sync_google_profile(ctx, name, address, verified=False)
    assert unsure.name == name
    assert unsure.email_address == user.email_address
    assert not unsure.verified

    sure = user.sync_google_profile(ctx, name, address, verified=True)
    assert sure.name == name
    assert sure.email_address == address
    assert sure.verified


@pytest.mark.parametrize(
    ("timezone", "day"), [("America/New_York", 31), ("Asia/Tokyo", 1)]
)
def test_what_day_it_is_depends_on_where_they_are(timezone: str, day: int) -> None:
    """At 8 in the evening in London it is tomorrow in Tokyo."""
    user = User.new_user(
        make_domain_context(),
        email_address=EmailAddress("ada@example.com"),
        name=UserName("Ada"),
        timezone=Timezone(timezone),
        role=UserRole.STANDARD,
        verified=True,
        auth_sign_up_method=UserAuthMethod.LOCAL,
    )

    assert user.local_date(Timestamp(pendulum.datetime(2026, 12, 31, 20))).day == day
