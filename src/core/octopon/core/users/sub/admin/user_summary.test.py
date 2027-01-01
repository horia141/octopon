"""Tests for what an admin sees about a user."""

from octopon.core.common.email_address import EmailAddress
from octopon.core.common.timezone import Timezone
from octopon.core.testing.config import make_domain_context
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.name import UserName
from octopon.core.users.role import UserRole
from octopon.core.users.root import User
from octopon.core.users.sub.admin.user_summary import AdminUserSummary


def test_has_who_they_are_and_in_how_many_organisations() -> None:
    """And nothing else."""
    user = User.new_user(
        make_domain_context(),
        email_address=EmailAddress("ada@example.com"),
        name=UserName("Ada"),
        timezone=Timezone("Europe/London"),
        role=UserRole.STANDARD,
        verified=False,
        auth_sign_up_method=UserAuthMethod.LOCAL,
    )

    assert AdminUserSummary.from_user(user, 2) == AdminUserSummary(
        ref_id=user.ref_id,
        name=UserName("Ada"),
        email_address=EmailAddress("ada@example.com"),
        role=UserRole.STANDARD,
        verified=False,
        auth_sign_up_method=UserAuthMethod.LOCAL,
        organisation_count=2,
    )
