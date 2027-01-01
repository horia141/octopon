"""Tests for an organisation."""

from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from jupiter.framework.update_action import UpdateAction
from octopon.core.testing.config import make_domain_context
from octopon.core.users.sub.organisation.name import OrganisationName
from octopon.core.users.sub.organisation.root import Organisation


def test_an_organisation_has_a_name() -> None:
    """From when it was created."""
    organisation = Organisation.new_organisation(
        make_domain_context(), name=OrganisationName("Analytical Engines")
    )

    assert organisation.name == OrganisationName("Analytical Engines")
    assert organisation.created_time == DEFAULT_TEST_TIME


def test_an_organisation_changes_its_name() -> None:
    """Or keeps it."""
    ctx = make_domain_context()
    organisation = Organisation.new_organisation(ctx, name=OrganisationName("Looms"))

    renamed = organisation.update(
        ctx, name=UpdateAction.change_to(OrganisationName("Engines"))
    )

    assert renamed.name == OrganisationName("Engines")
    assert renamed.update(ctx, name=UpdateAction.do_nothing()).name == renamed.name
