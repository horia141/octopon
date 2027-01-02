"""Tests for where work on an app is kept."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.sub.source.branch import (
    SourceBranch,
    SourceBranchDatabaseDecoder,
    SourceBranchDatabaseEncoder,
)


def test_it_can_be_saved() -> None:
    """As its name."""
    branch = SourceBranch("quick-edit-12")

    saved = SourceBranchDatabaseEncoder().encode(branch)

    assert saved == str(branch) == "quick-edit-12"
    assert SourceBranchDatabaseDecoder().decode(saved) == branch


@pytest.mark.parametrize(
    "name", ["", "main", "quick-edit", "-1", "a/../b-1", "Quick-1", "a-1\n", "a-1~1"]
)
def test_others_are_refused(name: str) -> None:
    """Most of all the one that has the app itself."""
    with pytest.raises(InputValidationError, match="name of a branch"):
        SourceBranch(name)
