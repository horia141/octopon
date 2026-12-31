"""Tests for an organisation."""

from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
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
