"""Tests for an app."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.update_action import UpdateAction
from octopon.core.apps.description import AppDescription
from octopon.core.apps.name import AppName
from octopon.core.apps.root import App
from octopon.core.archival_reason import OctoponArchivalReason
from octopon.core.testing.config import make_domain_context

_CTX = make_domain_context()


def _app() -> App:
    return App.new_app(
        _CTX, EntityId("12"), AppName("Groceries"), AppDescription("What to buy")
    )


def test_only_what_should_change_does() -> None:
    """The description can also go."""
    renamed = _app().update(
        _CTX,
        name=UpdateAction.change_to(AppName("Shopping")),
        description=UpdateAction.do_nothing(),
    )
    emptied = renamed.update(
        _CTX, name=UpdateAction.do_nothing(), description=UpdateAction.change_to(None)
    )

    assert (renamed.name, renamed.description) == (
        AppName("Shopping"),
        AppDescription("What to buy"),
    )
    assert (emptied.name, emptied.description) == (AppName("Shopping"), None)


def test_an_archived_app_changes_only_once_restored() -> None:
    """Restoring it brings it back as it was."""
    archived = _app().mark_archived(_CTX, OctoponArchivalReason.USER)

    with pytest.raises(InputValidationError, match="Restore"):
        archived.update(
            _CTX,
            name=UpdateAction.change_to(AppName("Shopping")),
            description=UpdateAction.do_nothing(),
        )

    restored = archived.restore(_CTX)
    assert not restored.archived
    assert restored.archived_time is None
    assert restored.archival_reason is None
    assert restored.name == AppName("Groceries")


def test_there_is_nothing_to_restore_of_one_that_is_not_archived() -> None:
    """So nothing happens to it."""
    app = _app()

    assert app.restore(_CTX) is app
