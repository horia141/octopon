"""Tests for a template."""

from jupiter.framework.realm.realm import WebRealm
from octopon.core.apps.sub.template.name import AppTemplateName
from octopon.core.apps.sub.template.template import AppTemplate
from octopon.core.apps.sub.template.version import AppTemplateVersion
from octopon.core.testing.codecs import encoded_in


def test_a_site_gets_what_people_choose_by() -> None:
    """And the name, to say which one it was."""
    template = AppTemplate(
        name=AppTemplateName("empty"),
        version=AppTemplateVersion("1.0.0"),
        title="Empty",
        purpose="Anything",
        contents="Nothing",
    )

    assert encoded_in(template, WebRealm) == {
        "name": "empty",
        "version": "1.0.0",
        "title": "Empty",
        "purpose": "Anything",
        "contents": "Nothing",
    }
